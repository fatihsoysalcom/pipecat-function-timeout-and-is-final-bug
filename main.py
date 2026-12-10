import asyncio

# Simulating Pipecat's real-time streaming frame processing and function calling timeout mechanics.
# The article highlights how an unfinalized transcription chunk (is_final=False) can bypass or stall
# expected timeout triggers during LLM function calls.

class TranscriptionFrame:
    def __init__(self, text: str, is_final: bool):
        self.text = text
        self.is_final = is_final

class FunctionCallTimeoutError(Exception):
    pass

async def simulate_llm_function_execution(frame: TranscriptionFrame, timeout_seconds: float):
    print(f"Processing frame: '{frame.text}' (is_final={frame.is_final})")
    
    # The Hidden Trap: If is_final is False, real-time pipelines often defer or skip execution triggers
    # waiting for stability, effectively neutralizing strict timeout enforcement or holding execution.
    if not frame.is_final:
        print("-> [WARNING] is_final=False detected. Function execution and timeout trigger deferred.")
        return "Deferred"

    try:
        # Simulating an external API call or tool execution with timeout
        print(f"-> Executing function call with timeout: {timeout_seconds}s...")
        await asyncio.sleep(2.0)  # Simulate slow external API
        return "Success"
    except asyncio.TimeoutError:
        raise FunctionCallTimeoutError("Function call exceeded maximum allotted time!")

async def main():
    # Scenario 1: Partial transcript (is_final=False) - timeout mechanism is bypassed / ignored
    partial_frame = TranscriptionFrame(text="Turn off the li", is_final=False)
    try:
        result1 = await simulate_llm_function_execution(partial_frame, timeout_seconds=1.0)
        print(f"Result 1: {result1}\n")
    except FunctionCallTimeoutError:
        print("Timeout triggered (Unexpected for is_final=False)\n")

    # Scenario 2: Finalized transcript (is_final=True) - timeout mechanism correctly enforces bounds
    final_frame = TranscriptionFrame(text="Turn off the lights", is_final=True)
    try:
        # Setting a tight timeout of 1.0s while simulated task takes 2.0s
        await asyncio.wait_for(
            simulate_llm_function_execution(final_frame, timeout_seconds=1.0),
            timeout=1.0
        )
    except asyncio.TimeoutError:
        print("-> [SUCCESS] Timeout successfully triggered because is_final=True!")

if __name__ == "__main主要的":
    asyncio.run(main())
