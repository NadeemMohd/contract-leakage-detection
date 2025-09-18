
# Azure ARGUS Document Understanding Sample Code

## 1. Extract Email & Attachments (Python Azure Function)

def extract_email(msg):
    from email import message_from_string
    import base64, json

    email_content = msg.get_body().decode('utf-8')
    email_msg = message_from_string(email_content)

    attachments = []
    for part in email_msg.walk():
        if part.get_content_maintype() != 'multipart' and part.get_filename():
            attachment_content = base64.b64encode(part.get_payload(decode=True)).decode('utf-8')
            attachments.append({
                "filename": part.get_filename(),
                "content": attachment_content
            })

    return json.dumps(attachments)

## 2. OCR Function using Azure Document Intelligence

def run_ocr(file_path):
    from azure.ai.formrecognizer import DocumentAnalysisClient
    from azure.core.credentials import AzureKeyCredential

    endpoint = "<your-doc-intelligence-endpoint>"
    key = "<your-key>"
    client = DocumentAnalysisClient(endpoint, AzureKeyCredential(key))

    with open(file_path, "rb") as f:
        poller = client.begin_analyze_document("prebuilt-document", f)
        result = poller.result()

    text = ""
    for page in result.pages:
        for line in page.lines:
            text += line.content + "\n"
    return text

## 3. GPT Extraction Function (Combine Prompt + OCR Output)

def extract_from_ocr(ocr_text):
    import openai, os

    openai.api_type = "azure"
    openai.api_base = os.getenv("AZURE_OPENAI_ENDPOINT")
    openai.api_version = "2023-05-15"
    openai.api_key = os.getenv("AZURE_OPENAI_KEY")

    prompt = f"""
    You are an intelligent document understanding agent. Extract relevant fields from this text:

    {ocr_text}

    Provide output in JSON format.
    """

    response = openai.ChatCompletion.create(
        engine="gpt-4",
        messages=[
            {"role": "system", "content": "You are a document extraction assistant."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.2
    )

    return response.choices[0].message.content

## 4. GPT Evaluation Function

def evaluate_extraction(gpt_output_json):
    import openai

    prompt = f"""
    Validate the following data for structure, completeness, and logic:

    {gpt_output_json}

    Respond with 'Valid' or list issues in JSON.
    """

    response = openai.ChatCompletion.create(
        engine="gpt-4",
        messages=[
            {"role": "system", "content": "You validate data extracted from documents."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.3
    )

    return response.choices[0].message.content

## 5. Store Final Output in Cosmos DB

def write_to_cosmos(data):
    from azure.cosmos import CosmosClient

    url = "<cosmos-db-url>"
    key = "<key>"
    client = CosmosClient(url, credential=key)
    db = client.get_database_client("ARGUS_DB")
    container = db.get_container_client("DocumentResults")
    container.create_item(body=data)

## 6. Optional Query GPT for Custom Questions

def query_extracted_data(gpt_data, user_question):
    import openai

    prompt = f"""
    Based on this data, answer the question:

    Data:
    {gpt_data}

    Question: {user_question}
    """

    response = openai.ChatCompletion.create(
        engine="gpt-4",
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    return response.choices[0].message.content
