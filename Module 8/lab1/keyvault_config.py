
import os

from dotenv import load_dotenv
from azure.identity import AzureCliCredential
from azure.keyvault.secrets import SecretClient

load_dotenv()


class AzureSecureConfig:

    def __init__(self):
        vault_name = os.environ["AZURE_KEY_VAULT_NAME"]

        self.credential = AzureCliCredential()

        self.vault_url = (
            f"https://{vault_name}.vault.azure.net/"
        )

        self.secret_client = SecretClient(
            vault_url=self.vault_url,
            credential=self.credential
        )

    def get_secret(self, secret_name):
        secret = self.secret_client.get_secret(secret_name)
        return secret.value

    def load_configuration(self):

        return {
            "azure_openai_endpoint": self.get_secret(
                os.environ["AZURE_OPENAI_ENDPOINT_SECRET"]
            ),

            "content_safety_endpoint": self.get_secret(
                os.environ["CONTENT_SAFETY_ENDPOINT_SECRET"]
            ),

            "openai_deployment": os.environ[
                "AZURE_OPENAI_DEPLOYMENT_NAME"
            ],

            "embedding_deployment": os.environ[
                "AZURE_EMBEDDING_DEPLOYMENT_NAME"
            ],

            "credential": self.credential
        }


if __name__ == "__main__":

    config = AzureSecureConfig()
    settings = config.load_configuration()

    print("KEY VAULT AUTHENTICATION: SUCCESS")
    print("Azure OpenAI Endpoint: Retrieved")
    print("Content Safety Endpoint: Retrieved")
    print("Model Deployment:", settings["openai_deployment"])
    print("Embedding Deployment:", settings["embedding_deployment"])
