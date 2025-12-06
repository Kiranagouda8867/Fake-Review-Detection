import google.generativeai as genai

# Configure API
genai.configure(api_key="AIzaSyDyRudodC_GIvDHxZnEFg0ra5rs8f5oqi0")

print("Listing available models...")
for model in genai.list_models():
    if 'generateContent' in model.supported_generation_methods:
        print(f"Model: {model.name}")
        print(f"  Display name: {model.display_name}")
        print(f"  Supported methods: {model.supported_generation_methods}")
        print()
