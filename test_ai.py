"""
Test Hugging Face Transformers AI
"""
from transformers import pipeline
import warnings
warnings.filterwarnings('ignore')

print("="*60)
print("Testing Hugging Face AI on Your Mac")
print("="*60)
print("\n1. Loading AI model (takes 1-2 minutes first time)...")

try:
    # Load text generation model
    generator = pipeline('text-generation', model='distilgpt2')
    print("   SUCCESS: Model loaded!")
    
    print("\n2. Testing AI with a job-related prompt...")
    
    # Test prompt
    prompt = "Key data analyst skills include Python"
    result = generator(prompt, max_length=40, num_return_sequences=1, pad_token_id=50256)
    
    print(f"\n   Prompt: {prompt}")
    print(f"   AI Generated: {result[0]['generated_text']}")
    
    print("\n" + "="*60)
    print("SUCCESS! AI is working perfectly on your Mac!")
    print("="*60)
    
except Exception as e:
    print(f"\nERROR: {str(e)}")
    print("Please share this error with me.")