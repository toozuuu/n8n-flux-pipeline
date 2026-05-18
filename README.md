# n8n-flux-pipeline: Uncensored FLUX.2 Image Generator

This repository contains a complete, cost-effective architecture for generating high-quality, uncensored images from a local PC using [n8n](https://n8n.io/) and the serverless GPU platform [Modal](https://modal.com/).

Instead of renting an expensive Cloud PC or buying a massive local GPU, this pipeline orchestrates image generation by securely delegating the heavy lifting to an A100 GPU in the cloud. It uses the state-of-the-art **FLUX.2-klein-9B** model.

## 🏗️ Architecture
1. **Modal (Cloud GPU):** Hosts the `FLUX.2-klein-9B` open model. It provides a serverless API endpoint that only spins up when a request is made, keeping costs incredibly low (often free using the monthly $30 Modal credits).
2. **n8n (Local PC):** Runs locally via Docker. It acts as the orchestrator, taking user prompts and passing them to Modal.
3. **Local Storage:** The generated images are automatically streamed back from the cloud and saved directly to the local `output` folder.

## 🚀 Getting Started

### 1. Prerequisites
- [Docker](https://www.docker.com/) installed on your local PC.
- Python 3.10+ installed.
- A [Hugging Face](https://huggingface.co/) account with a generated Access Token. (You must accept the FLUX.2 agreement on HF).
- A [Modal](https://modal.com/signup) account.

### 2. Setup the Cloud GPU Backend (Modal)
Install the Modal CLI and authenticate:
```bash
pip install modal
modal setup
```

Save your Hugging Face token as a Modal secret (this allows the cloud GPU to securely download the gated FLUX model):
```bash
modal secret create my-huggingface-secret HF_TOKEN="your_hugging_face_token_here"
```

Deploy the API to the cloud:
```bash
modal deploy modal_app.py
```
*Note the generated API URL from the deployment output.*

### 3. Setup Local n8n Orchestrator
Start the local n8n container using Docker Compose:
```bash
docker compose up -d
```
This will start n8n at `http://localhost:5678` and create an `output` folder in this directory.

### 4. Import the Workflow
1. Open `http://localhost:5678` in your browser.
2. Click **Add Workflow**, then click the options menu (`...`) and select **Import from File**.
3. Select the `flux_workflow.json` file.
4. Open the **Generate via Modal** (HTTP Request) node and replace the URL with the one you got from the Modal deployment step.

### 5. Generate Images!
Open the **Set Prompt** node, type your desired prompt (e.g., `"Two beautiful girls smiling, cinematic lighting, 8k resolution, photorealistic, Canon EOS R5"`), and click **Test Workflow**. 

The image will be generated on the cloud and saved directly into your local `output/` folder!
