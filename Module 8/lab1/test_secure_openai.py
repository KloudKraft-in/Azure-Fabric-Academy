
from openai import OpenAI
from azure.identity import get_bearer_token_provider

from config.keyvault_config import AzureSecureConfig

# Retrieve configuration from Key Vault
settings = AzureSecureConfig().load_configuration()

credential = settings["credential"]

# Foundry Entra ID authentication
token_provider = get_bearer_token_provider(
    credential,
    "https://ai.azure.com/.default"
)

endpoint = settings["azure_openai_endpoint"].rstrip("/")

print("OpenAI endpoint host:", endpoint.split("//")[-1])
print("Deployment:", settings["openai_deployment"])

# OpenAI v1 client
client = OpenAI(
    base_url=f"{endpoint}/openai/v1/",
    api_key=token_provider
)

# Inference test
response = client.responses.create(
    model=settings["openai_deployment"],
    input="Respond with: Secure Key Vault authentication is working."
)

print("\nAZURE OPENAI CONNECTIVITY: SUCCESS")
print(response.output_text)
