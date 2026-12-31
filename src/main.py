from dotenv import load_dotenv
from google import genai

load_dotenv()

def main():
    client = genai.Client()

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents="Reply with 'Connection successful!' if you can read this.",
    )
    print(response.text)


if __name__ == "__main__":
    main()