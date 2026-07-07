from google import genai
client=genai.Client(api_key="google_api_key")
response=client.models.generate_content(
    model="gemini-2.5-flash",
    contents="Explain to me how does google gemini api does work "
)
print(response.text)    