from litellm import completion
import json
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def evaluate_quality(markdown_text, model="ollama/llama3"):
    """
    Evaluates the quality of the extracted markdown using an LLM.
    
    Args:
        markdown_text (str): The extracted markdown content.
        model (str): The model to use for evaluation. Defaults to "ollama/llama3".
        
    Returns:
        dict: A dictionary containing the score and reasoning.
    """
    
    # Get base_url from env or default to localhost
    import os
    base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    
    prompt = f"""
    You are a document QA specialist. Analyze the following extracted markdown for quality issues 
    (broken tables, garbled text, formatting errors, missing content).
    
    Markdown Content (Truncated if too long):
    ---
    {markdown_text[:4000]}
    ---
    
    Provide a quality score from 1 to 5 (5 being perfect) and a brief reasoning.
    
    Return ONLY valid JSON in the following format: 
    {{ "score": 1-5, "reasoning": "..." }}
    """
    
    try:
        response = completion(
            model=model, 
            api_base=base_url,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"} # Valid for some providers like OpenAI/vLLM
        )
        content = response.choices[0].message.content
        
        # Parse JSON
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            # Fallback if model returns raw text despite instructions
            logger.warning("Failed to parse JSON from LLM response")
            return {"score": 0, "reasoning": f"Failed to parse LLM response: {content[:100]}..."}
            
    except Exception as e:
        logger.error(f"LLM Evaluation failed: {e}")
        return {"score": 0, "reasoning": f"Evaluation error: {str(e)}"}

if __name__ == "__main__":
    # Test
    sample = "# Title\n\nThis is a test."
    print(evaluate_quality(sample, model="gpt-3.5-turbo")) # Use a lightweight model for test if available
