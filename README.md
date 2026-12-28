# Healthcare Assistant on Azure AI Foundry

Build a hospital services assistant in Python, starting with a single model call and working up to a team of agents that can look up sample records and coordinate appointments.

**Companion to the video *Azure AI Foundry — HealthCare Assistant*.** The six labs use Microsoft Foundry, the Azure AI Projects SDK, and Microsoft Agent Framework. Each lab runs from the command line. You can compare how the same question changes when you give an agent access to documents or Python functions.

> [!TIP]
> Try asking **“Can my brother visit me in the ICU at 9 pm tonight?”** in Lab 2. Ask again after Lab 4. The first agent has instructions alone. The second can search a policy that gives the exact visiting hours.

[Video guide](#video-guide) · [Setup](#setup) · [Walkthrough](#walkthrough) · [Offline checks](#offline-checks) · [Troubleshooting](#troubleshooting) · [Cleanup](#cleanup)

> [!WARNING]
> **Educational demo. Use synthetic data only.** The scripts send prompts and potentially tool results to cloud services. Lab 4 uploads documents. The examples do not authenticate patients, enforce patient-level access, or schedule real appointments. Keep real patient records and confidential documents out of this project. The assistant is unsuitable for clinical decisions, emergencies, or medical advice.

## Video guide

[![Watch the video](https://img.youtube.com/vi/hPS_QXPEGPE/maxresdefault.jpg)](https://www.youtube.com/watch?v=hPS_QXPEGPE)

Times are approximate. The links open the corresponding files in this repository.

| Video | Topic | Follow along |
| --- | --- | --- |
| 00:00 | Healthcare assistant architecture | [How the pieces fit](#how-the-pieces-fit) |
| 01:15 | Prerequisites | [Setup](#setup) |
| 02:45 | Create the Foundry project and deploy a model | [Configuration template](.env-example) |
| 05:30 | Set up Python and install dependencies | [requirements.txt](requirements.txt) |
| 14:20 | Make a first model call | [01_chat.py](src/01_chat.py) |
| 17:30 | Publish a prompt agent | [02_create_agent.py](src/02_create_agent.py) |
| 22:10 | Test conversation history | [02_chat_with_agent.py](src/02_chat_with_agent.py) |
| 23:50 | Define tools for hospital data | [hospital_tools.py](src/hospital_tools.py) |
| 32:10 | Connect tools to a scheduling agent | [03_tools.py](src/03_tools.py) |
| 35:20 | Add retrieval-augmented generation (RAG) | [04_RAG.py](src/04_RAG.py) |
| 41:25 | Coordinate records and scheduling specialists | [05_care_team.py](src/05_care_team.py) |
| 49:35 | Connect to Microsoft Learn using Model Context Protocol (MCP) | [06_mcp.py](src/06_mcp.py) |

## How the pieces fit

The video presents one hospital scenario. The repository implements it as **separate demonstrations**. Running the chat script does not automatically enable the scheduling tools, specialist agents, or Microsoft Learn connection.

```mermaid
flowchart TD
    A["Python command line"] --> B["Lab 1 · Direct model call"]
    A --> C["Lab 2 · CareAssistant"]
    D["Lab 4 · Policy indexing"] --> E["Vector store and File Search"]
    E -->|"Attached to a new agent version"| C
    A --> F["Lab 3 · Scheduling assistant"]
    A --> G["Lab 5 · Care coordinator"]
    G --> H["Records specialist"]
    G --> I["Scheduling specialist"]
    F --> J["Local Python tools"]
    H --> J
    I --> J
    J --> K["Sample JSON records"]
    J --> L["Simulated booking confirmation"]
    A --> M["Lab 6 · IT help desk"]
    M --> N["Microsoft Learn MCP server"]
```

All six labs use a Foundry model deployment. Labs 2 and 4 publish versions of the same named agent, `careassistant-agent`. Labs 3, 5, and 6 run the agent logic in your Python process and use `FoundryChatClient` for model calls. Labs 3, 5, and 6 can run independently once your Azure connection works.

### Which source should answer a question?

| Question | Source | Why it matters |
| --- | --- | --- |
| “What does a care coordinator do?” | Model knowledge | A general explanation needs no patient record. |
| “Which appointments are listed for James?” | Local JSON tools | The answer should match the records for a specific ID. |
| “Can I visit the ICU at 9 pm?” | Policy files | The answer depends on a written rule. |
| “Is a follow-up already booked?” | Records and scheduling specialists | The coordinator first needs a patient ID, then the relevant bookings. |
| “How can Foundry help our IT team?” | Microsoft Learn MCP server | The agent can consult technical documentation and name its source. |

## Setup

### 1. Prepare your environment

- Use a dedicated Azure project for the tutorial. You need access to a subscription, a model deployment, and permission to create agents, files, and vector stores for the corresponding labs.
- Install [Python](https://www.python.org/downloads/) and the [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli). Python 3.11 or 3.12 is a suggested starting point. The repository does not pin a Python version.
- Use a terminal or [Visual Studio Code](https://code.visualstudio.com/). Internet access is required for the Azure examples and for the Microsoft Learn server in Lab 6.
- For a local-only first look, skip to [Offline checks](#offline-checks). These use the Python standard library.

### 2. Create a Foundry project and model deployment

Open [Microsoft Foundry](https://ai.azure.com/), create or select a project, and deploy a chat model. Choose a deployment that supports the features you want to try, including tool calling for the agent examples. Copy the **project endpoint** and **deployment name**. The template uses `gpt-5.4-mini` as an example. Use the name you assigned to your deployment.

Azure usage can incur charges. Check your subscription and project before running the examples, especially when repeating the indexing lab.

### 3. Install the project

Extract the ZIP or clone the repository. Open a terminal **in the folder that contains `requirements.txt`, `src/`, and `data/`**. Run the following commands from that folder.

**Windows PowerShell**

```powershell
python --version
az version
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
```

**macOS or Linux**

```bash
python3 --version
az version
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
```

If PowerShell prevents activation, use `.\.venv\Scripts\python.exe` in place of `python` for the installation and lab commands.

### 4. Configure the environment

Copy [`.env-example`](.env-example) to `.env` in the repository root. Keep an existing `.env` if you have already configured it.

```powershell
# Windows PowerShell
if (!(Test-Path .env)) { Copy-Item .env-example .env }
```

```bash
# macOS or Linux
test -f .env || cp .env-example .env
```

Replace the sample values in `.env` with your own settings.

```dotenv
FOUNDRY_PROJECT_ENDPOINT=https://<resource>.services.ai.azure.com/api/projects/<project>
FOUNDRY_RESOURCE_ENDPOINT=https://<resource>.services.ai.azure.com/
FOUNDRY_MODEL_DEPLOYMENT_NAME=gpt-5.4-mini
```

| Variable | How the scripts use it |
| --- | --- |
| `FOUNDRY_PROJECT_ENDPOINT` | Connects to the project. Include the full project path. |
| `FOUNDRY_MODEL_DEPLOYMENT_NAME` | Selects the deployment for direct calls and agent definitions. The chat client in Lab 2 uses the named agent's configuration. |
| `FOUNDRY_RESOURCE_ENDPOINT` | Included in the template for reference. None of the supplied scripts reads this variable. |

The included [`.gitignore`](.gitignore) excludes `.env`. Keep credentials and local settings out of commits.

### 5. Sign in to Azure

```bash
az login
az account show --output table
```

If the wrong subscription is active, select the one containing your project.

```bash
az account set --subscription "<subscription-name-or-id>"
```

Labs 1, 2, and 4 use `DefaultAzureCredential`. Labs 3, 5, and 6 explicitly use `AzureCliCredential`. If one group works and the other fails, check which account each credential is using. The examples do not read a model API key.

## Walkthrough

### Lab 1 · Verify the model connection

```bash
python src/01_chat.py
```

The script creates an `AIProjectClient`, gets an OpenAI-compatible client, and sends one request through the Responses API. Look for a two-sentence explanation of a hospital care coordinator's role. Resolve connection or deployment errors here before creating agents.

### Lab 2 · Publish CareAssistant and start a conversation

```bash
python src/02_create_agent.py
python src/02_chat_with_agent.py
```

The first command publishes a version of `careassistant-agent` and prints its version number. The second starts a new conversation. Try these messages in the same session.

```text
What are the visiting hours?
My brother is in the ICU. Can I visit him at 9 pm tonight?
quit
```

The agent should remember the topic across messages and acknowledge missing hospital-specific information. The initial definition has no policy search tool. To start another conversation, rerun only the chat command. Both interactive scripts accept `quit` or `exit`.

### Lab 3 · Call Python functions for scheduling

```bash
python src/03_tools.py
```

Try a lookup followed by a request that depends on the previous turn.

```text
Find James Okafor.
Which appointments are listed for him?
Simulate a booking for Physical Therapy on 2027-01-15.
quit
```

[The tool definitions](src/hospital_tools.py) show precisely what the model can request.

| Function | Behavior |
| --- | --- |
| `find_patient(name)` | Matches full or partial names without regard to case in [patients.json](data/patients.json). A partial name can return multiple records. |
| `get_appointments(patient_id)` | Returns every matching entry in [appointments.json](data/appointments.json), including pending entries. It does not filter by the current date. |
| `book_appointment(patient_id, department, preferred_day)` | Returns a simulated JSON confirmation. It does not check availability, reserve a slot, or write to disk. |

**Check your result.** James maps to `PAT-1002`. The supplied data contains a confirmed Orthopedics appointment and a pending Physical Therapy appointment. A second lookup after the simulated booking should still return the original two entries.

### Lab 4 · Answer questions from hospital policies

```bash
python src/04_RAG.py
```

The script creates a vector store named `firstcare-policies`, uploads every Markdown file in [data/policies](data/policies/), and waits for indexing. It publishes a new version of `careassistant-agent` with File Search, then asks the ICU question automatically.

**Compare the answer with the source.** The sample [visiting hours policy](data/policies/visiting_hours.md) lists ICU visiting hours of 10 am to 8 pm. A 9 pm visit falls outside that window. Look for the specific ICU rule in the answer.

Run `python src/02_chat_with_agent.py` again to try additional questions.

| Try asking | Check against |
| --- | --- |
| How long does an itemized bill take? | [Billing FAQ](data/policies/billing_faq.md) specifies 7 business days. |
| When is the discharge summary sent to the primary care provider? | [Discharge process](data/policies/discharge_process.md) specifies 48 hours. |
| What is the weekend parking fee? | The supplied policies do not specify a fee. Watch for an invented price. |

> [!IMPORTANT]
> Each run of Lab 4 creates a fresh vector store and agent version. Editing a local document does not update an existing index. Running `02_create_agent.py` again publishes a basic version without File Search. Use the chat script alone when you just want to ask another question.

### Lab 5 · Coordinate a team of agents

```bash
python src/05_care_team.py
```

The coordinator exposes two specialist agents through `as_tool()`. The **RecordsSpecialist** finds Richa Pathak's ID. The **SchedulingSpecialist** uses that ID to check for a cardiology follow-up and can simulate a booking. The **CareCoordinator** combines the findings into a single response.

The task is embedded in `main()`. Review the result against the sample data. A cardiology appointment already exists on **July 29, 2026**. Both that appointment and the proposed fallback date of July 28 fall outside the task's two-week window following June 15. An existing appointment alone does not satisfy the timing requirement.

To reproduce the scope test from the video, temporarily replace the `task` assignment with `task = "What is 12 + 5?"` and rerun the script. The coordinator is instructed to decline unrelated requests. Restore the original task afterward. This exercise tests prompt behavior. Access control requires separate enforcement.

### Lab 6 · Search Microsoft Learn through MCP

```bash
python src/06_mcp.py
```

The script opens a connection to the [Microsoft Learn MCP server](https://learn.microsoft.com/api/mcp), discovers its tools, and supplies them to `ITHelpdeskAgent`. The built-in question asks how Foundry could help a hospital. Look for a response that names the Microsoft Learn page it used.

Change the question inside `agent.run(...)` to explore another Azure topic. This example uses a separate IT agent. Keep its queries free of patient information.

## Offline checks

Run this from the repository root to verify the sample data and mock booking without Azure, an API key, or third-party packages.

```bash
python -c "import json; from src.hospital_tools import find_patient, get_appointments, book_appointment; p=json.loads(find_patient('James'))[0]['id']; print(p); print(len(json.loads(get_appointments(p)))); print(json.loads(book_appointment(p, 'Physical Therapy', '2027-01-15'))['confirmationCode'])"
```

The original files produce the following output.

```text
PAT-1002
2
NGH-1002-20270115
```

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Python cannot import a package | Run `python -m pip check` and verify that the interpreter belongs to the environment where you installed the requirements. |
| Missing `FOUNDRY_PROJECT_ENDPOINT` or deployment name | Check the filename is exactly `.env`, verify the variable names, and restart the script. |
| Sign-in fails or access is denied | Run `az account show`, verify the tenant and subscription, and confirm your identity has access to the relevant project operations. |
| Model or project cannot be found | Compare the full project endpoint and deployment name with the values in Foundry. The resource root alone omits the project. |
| Agent cannot be found | Publish it with `02_create_agent.py` in the same project before starting the first chat. |
| Policy answers lack supporting details | Check the indexing output for all three files and verify that the agent version includes File Search. |
| A booking disappears after a lookup | This is expected. The mock function only returns a confirmation. |
| MCP connection or import fails | Check outbound access to Microsoft Learn and inspect installed versions with `python -m pip show mcp agent-framework-core agent-framework-foundry`. The repository specifies `mcp>=1.24.0,<2`. |

## Demo limitations and cleanup

Agent instructions describe desired behavior. They do not guarantee it. The examples lack caller verification, authorization checks, a live scheduling backend, and clinical validation. Review tool outputs and source documents when evaluating responses.

### Cleanup

After the walkthrough, review the agent versions, conversations, uploaded policy files, vector stores, and model deployment in your tutorial project. Remove only resources created for the exercise that you no longer need. Closing the terminal leaves cloud resources in place. Run `deactivate` to exit the local virtual environment.

## Further reading

- [Microsoft Foundry documentation](https://learn.microsoft.com/azure/ai-foundry/)
- [Microsoft Agent Framework documentation](https://learn.microsoft.com/agent-framework/)
- [Azure AI Projects SDK for Python](https://pypi.org/project/azure-ai-projects/)
- [Agent Framework Foundry package and SDK compatibility](https://pypi.org/project/agent-framework-foundry/)
- [Model Context Protocol](https://modelcontextprotocol.io/)
