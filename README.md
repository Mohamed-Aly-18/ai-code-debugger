# ai-code-debugger
AI-powered debugging tool that runs a multi-step LLM feedback loop to analyze, fix, and validate code errors. Submits buggy code and error to Claude, executes the fix in a sandboxed subprocess, and re-feeds failures back - up to 3 iterations. Built with Flask and Anthropic API.
