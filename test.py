from google import genai

# Initialize the new preferential Google GenAI SDK for Vertex AI
client = genai.Client(
    vertexai=True,
    project="gd-gcp-internship-ds",
    location="us-central1"
)

print("Sending query to Gemini 2.5 Flash...")

# CHANGED: Updated the deprecated model to the current active 2.5 version
response = client.models.generate_content(
    model='gemini-2.5-flash',
    contents='Explain the concept of Agentic AI in exactly one sentence.',
)

print("\n--- Response from Gemini ---")
print(response.text)