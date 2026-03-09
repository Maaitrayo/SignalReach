You are helping me design and implement a Python project.

Your task is NOT to immediately generate code. Instead, first plan the entire system architecture and implementation roadmap.

Project Name:
AI Outreach Proposal Generator

Goal:
Build a Python system that generates customized outreach emails and technical proposals for companies by analyzing their website and combining that information with my AI agency's capabilities.

Input Data:
1. A text file containing company names
2. A folder containing PDFs related to my AI agency
3. PDFs of my co-founders' CVs

Goal Output:
For each company, generate:
1. A personalized outreach email
2. A short proposal explaining how our agency can help their product development
3. Suggestions for AI or software improvements for that company

High Level Flow:

1. Read company name from list
2. Perform web search to find company website
3. Ask the user to verify the detected website (manual confirmation)
4. Fetch website sitemap if available
5. Extract internal links from the website
6. Crawl relevant pages
7. Extract and clean text content
8. Load and parse agency PDF documents
9. Combine company research + agency context
10. Construct a structured prompt
11. Send prompt to an LLM (initially Mistral API)
12. Generate outreach email + proposal
13. Save results to an outputs folder

Technical Requirements:

Language:
Python 3.11+

Package manager:
uv

Environment:
Use .env for secrets

Initial LLM:
Mistral API

Future:
Support multiple LLM providers.

Project Structure Requirement:
Use src-based architecture.

Example:

src/
    discovery/
    crawler/
    parser/
    context/
    prompts/
    llm/
    pipeline/
    utils/

Required Components:

1. Company discovery module
   - performs web search
   - finds official company website

2. Website verification step
   - user confirms the detected URL

3. Website crawler
   - detect sitemap.xml
   - extract internal links
   - limit crawl depth

4. Content extraction
   - remove navigation/footer/scripts
   - clean text

5. PDF reader
   - read all PDFs from agency context folder
   - extract text

6. Context builder
   - combine company research with agency context

7. Prompt builder
   - generate structured prompts for the LLM

8. LLM client layer
   - base interface
   - mistral implementation
   - easy to add OpenAI or Gemini later

9. Proposal generator
   - generate email + proposal

10. Output manager
   - save proposals as markdown files

Constraints:

- modular design
- avoid monolithic scripts
- functions must include type hints
- code must be easily extensible
- design for maintainability

Environment variables should be stored in .env:

MISTRAL_API_KEY
USER_AGENT

Libraries you may use:

requests
beautifulsoup4
lxml
duckduckgo-search
pdfminer.six
python-dotenv
pydantic

Your tasks:

1. Design the system architecture
2. Propose the project folder structure
3. Define modules and responsibilities
4. Define the data flow between modules
5. Define interfaces for each module
6. Define the LLM abstraction layer
7. Define prompt design strategy
8. Suggest libraries for crawling and parsing
9. Provide an implementation roadmap in steps
10. Suggest improvements to the architecture

Do not generate code yet.

First provide a detailed project plan.