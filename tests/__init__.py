import os

# Set all neccessary environment variables before invoking any tests.
# This is required so that the configuration classes can find the example.* files.
os.environ["AUTH_CONTEXT"] = "./tests/example.auth.context.yaml"
os.environ["SETTINGS_CONFIG"] = "./tests/example.settings.yaml"
