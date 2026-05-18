import modal
import os
import io
from fastapi import Request, Response
from pydantic import BaseModel

class PromptRequest(BaseModel):
    prompt: str = "a beautiful landscape"

# Define the Modal app
app = modal.App("flux-2-klein-9b-api")

# Define the environment: we need diffusers, transformers, accelerate, etc.
image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install(
        "torch",
        "transformers",
        "diffusers",
        "accelerate",
        "sentencepiece",
        "fastapi[standard]"
    )
)

# Use an A100 or H100 GPU since it's a 9B model
# We also attach the Hugging Face token secret that you need to create
@app.cls(gpu="A100", image=image, secrets=[modal.Secret.from_name("my-huggingface-secret")])
class FluxModel:
    @modal.enter()
    def load_model(self):
        import torch
        from diffusers import DiffusionPipeline
        
        print("Loading model...")
        # Load the FLUX.2-klein-9B model
        self.pipe = DiffusionPipeline.from_pretrained(
            "black-forest-labs/FLUX.2-klein-9B",
            torch_dtype=torch.bfloat16,
            token=os.environ["HF_TOKEN"]
        )
        self.pipe.to("cuda")
        print("Model loaded.")

    @modal.method()
    def generate(self, prompt: str):
        import torch
        image = self.pipe(
            prompt=prompt,
            output_type="pil",
            num_inference_steps=4 # Klein 9B Distilled takes ~4 steps
        ).images[0]
        
        # Convert to bytes
        byte_stream = io.BytesIO()
        image.save(byte_stream, format="JPEG")
        return byte_stream.getvalue()

    # Expose as a web endpoint
    @modal.fastapi_endpoint(method="POST")
    def generate_web(self, item: PromptRequest):
        prompt = item.prompt
        image_bytes = self.generate.local(prompt)
        return Response(content=image_bytes, media_type="image/jpeg")
