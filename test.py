# from dotenv import load_dotenv
# from agents import (
#     Agent, Runner, OpenAIChatCompletionsModel, AsyncOpenAI,
#     TResponseInputItem, input_guardrail,
#     GuardrailFunctionOutput, RunContextWrapper
# )
# import os
# from agents.run import RunConfig
# from pydantic import BaseModel

# # --- Load environment variables ---
# load_dotenv()
# gemini_api_key = os.getenv("GEMINI_API_KEY")

# # --- External client ---
# external_client = AsyncOpenAI(
#     api_key=gemini_api_key,
#     base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
# )

# # --- Model config ---
# Model = OpenAIChatCompletionsModel(
#     model="gemini-2.0-flash",
#     openai_client=external_client
# )
# config = RunConfig(
#     model=Model,
#     model_provider=external_client,
#     tracing_disabled=True
# )

# # ---------- Guardrail ----------
# class PoliticsOutput(BaseModel):
#     is_Politics: bool
#     reasoning: str

# guardrail_agent = Agent(
#     name="Guardrail check",
#     instructions="Check if the user is asking about politics. "
#                  "Return is_Politics=True if yes, otherwise False. "
#                  "Always include reasoning.",
#     output_type=PoliticsOutput,
#     model=Model
# )

# @input_guardrail
# async def politics_guardrail(
#     ctx: RunContextWrapper[None], agent: Agent, input: str | list[TResponseInputItem]
# ) -> GuardrailFunctionOutput:
#     result = await Runner.run(guardrail_agent, input, context=ctx.context)
#     return GuardrailFunctionOutput(
#         output_info=result.final_output,
#         tripwire_triggered=result.final_output.is_Politics,
#     )

# # ---------- Main Agent ----------
# agent = Agent(
#     name="Assistant",
#     instructions="You are a helpful assistant.",
#     model=Model,
#     input_guardrails=[politics_guardrail]   # ✅ wrap in a list
# )

# result = Runner.run_sync(agent, "what is capital of pakistan?",run_config=config)

# print(result.final_output)
