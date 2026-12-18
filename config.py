from dotenv import load_dotenv

# Read .env and put ANTHROPIC_API_KEY into the environment.
# The Anthropic SDK looks for it there by itself, so we never handle the key in our code.
load_dotenv()

# Same settings for both conditions. Change them here, and only here.
MODEL = "claude-sonnet-5-5"
EFFORT = "high"
MAX_TOKENS = 16000

# this makes it possible to run the file on its own.
# Runs only when you start this file directly, not when another file imports it.
if __name__ == "__main__":
    import os
    print("Model:     ", MODEL)
    print("Effort:    ", EFFORT)
    print("Max tokens:", MAX_TOKENS)
    print("API key found:", "ANTHROPIC_API_KEY" in os.environ)