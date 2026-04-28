from services.llm_service import call_llm
from services.execution_engine import execute_code
from models.schemas import DebugRequest, IterationResult, DebugSession


MAX_ITERATIONS = 3


def run_debug_session(request: DebugRequest) -> DebugSession:
    """
    Feedback loop:
    1. Call LLM with code + error
    2. Extract and execute the fix
    3. On failure, send new error back to LLM
    4. Repeat up to MAX_ITERATIONS
    """
    iterations: list[IterationResult] = []
    current_code = request.code
    current_error = request.error
    prev_context = []

    final_success = False
    final_output = ""
    final_code = request.code

    for i in range(1, MAX_ITERATIONS + 1):
        try:
            llm_result = call_llm(
                code=current_code,
                error=current_error,
                language=request.language,
                previous_iterations=prev_context if i > 1 else None,
            )
        except Exception as e:
            iterations.append(IterationResult(
                iteration=i,
                llm_response=str(e),
                fixed_code="",
                execution_output="",
                execution_error=str(e),
                success=False,
            ))
            break

        fixed_code = llm_result.get("fixed_code") or current_code
        raw = llm_result.get("raw_response", "")
        exec_result = execute_code(fixed_code, request.language)

        iteration = IterationResult(
            iteration=i,
            llm_response=raw,
            fixed_code=fixed_code,
            execution_output=exec_result.stdout,
            execution_error=exec_result.stderr,
            success=exec_result.success,
            error_analysis=llm_result.get("error_analysis", ""),
            optimizations=llm_result.get("optimizations", ""),
            edge_cases=llm_result.get("edge_cases", ""),
            execution_notes=llm_result.get("execution_notes", ""),
        )
        iterations.append(iteration)

        if exec_result.success:
            final_success = True
            final_output = exec_result.stdout
            final_code = fixed_code
            break

        current_code = fixed_code
        current_error = exec_result.stderr
        prev_context.append({
            "fixed_code": fixed_code,
            "execution_error": exec_result.stderr,
            "llm_response": raw,
        })

        if i == MAX_ITERATIONS:
            final_code = fixed_code
            final_output = exec_result.stdout or exec_result.stderr

    return DebugSession(
        session_id=request.session_id,
        original_code=request.code,
        original_error=request.error,
        language=request.language,
        iterations=iterations,
        final_code=final_code,
        final_output=final_output,
        success=final_success,
        total_iterations=len(iterations),
    )
