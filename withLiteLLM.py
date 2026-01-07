import litellm
import os

#["Put in the O_P_E_N_A_I_API_K_E_Y"] = ""

# Non-streaming response
response = litellm.responses(
    model="openai/gpt-4o",
    #model="openai/ o1-pro",
    input="Tell me a three sentence bedtime story about a unicorn.",
    max_output_tokens=100
)

print(response)