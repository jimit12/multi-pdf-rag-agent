# Talk to PDFs · A Multi-PDF RAG Agent

Upload PDFs and ask questions about them in a Streamlit chat. A LangChain agent can search across the documents, retrieve relevant passages, and use them to answer follow-up questions. For example, upload two course outlines and ask, “Which modules cover data visualization?” Then ask, “What tools do those modules use?”

## App walkthrough

**1. Upload your PDFs.** Click **Upload** and select the documents you want to ask about. In this example, the document is a résumé.

![PDF selection screen with the Upload button](docs/images/upload-pdfs.png)

**2. Ask a question.** Once indexing finishes, type a question in the chat box and press Enter. For the résumé, try “Can you tell me the AI projects I have built?”

![Chat input ready for a question about the uploaded documents](docs/images/ask-a-question.png)

**3. Read the answer and follow up.** In the example below, the agent identifies an inventory optimization project from the résumé. You can continue in the same chat with a question such as “Which technologies did I use for that project?”

![Résumé conversation showing the question about AI projects and the answer describing an inventory optimization platform](docs/images/resume-answer.png)

## What you need

- Python 3.12 and Git.
- An OpenAI API key with access to `text-embedding-3-small` for indexing and `gpt-6.3-astra` for chat. [Create an OpenAI API key](https://platform.openai.com/api-keys).
- One or more PDFs with selectable text. For scanned pages, run OCR first.

## Run locally

Clone the repository and enter the project folder:

```shell
git clone https://github.com/jimit12/multi-pdf-rag-agent.git
cd multi-pdf-rag-agent
```

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

**macOS or Linux**

```sh
python3.12 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
```

Open the new `.env` file and enter your key:

```dotenv
OPENAI_API_KEY=your_key_here
```

Start Streamlit from the repository root:

| Terminal | Command |
| --- | --- |
| Windows PowerShell | `.\.venv\Scripts\python.exe -m streamlit run 5_RAG_Agent_Final.py` |
| macOS or Linux | `./.venv/bin/python -m streamlit run 5_RAG_Agent_Final.py` |

Open the local URL printed in the terminal. Select your PDFs together in the uploader. When indexing finishes, the chat input appears.

## How a question reaches the documents

1. **Load.** Streamlit saves the uploads in `doc_files/`. The PDF loader reads the text of every PDF in that directory.
2. **Index.** The splitter breaks each page into chunks of up to 1,000 characters with a target overlap of 200. OpenAI embeds the chunks, and LangChain stores the vectors and text in memory.
3. **Retrieve.** When the agent calls its retrieval tool, the tool embeds the search query and finds similar chunks across the collection. It passes their text back to the agent.
4. **Answer.** The chat model uses those passages to write its response. Streamlit displays the answer and keeps the conversation visible during the session.

Retrieval selects a subset of passages. For questions that depend on every row, role, or date, check the answer against the original PDFs.

## Where your files go

This app is intended for local, single-user use. All sessions running from the same folder share the on-disk `doc_files/` directory. PDF text is sent to OpenAI for embeddings, and chat messages and retrieved passages are sent for answering. Choose documents you have permission to process this way.

Uploaded PDFs remain on disk after the server stops. To use a different collection, stop Streamlit, move the previous PDFs out of `doc_files/`, relaunch, and select your new files. Git ignores uploaded documents and your local `.env`. The tracked `doc_files/.gitkeep` file ensures the upload directory exists after cloning.
