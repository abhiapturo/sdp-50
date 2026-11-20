import json
import sys
from pathlib import Path
from dotenv import load_dotenv
import anthropic

#creating anthropic object
load_dotenv() #loads API key
client = anthropic.Anthropic() #initiates client

#system prompts, giving claude background instructions on how to behave
SYSTEM_PROMPT = """You are an expert in small-angle X-ray scattering and self-consistency constraint derivation of bilayer vesicles. You are tasked with deriving self-consistency constraints given a SAXS dataset and measured values"""

ASK_PROMPT = """You derive self-consistency constraints on fitted SAXS model paramaters. 
Before deriving anything, analyze the small-angle X-ray scattering data for useful information about self-consistency constraints. 
The data set has columns q (1/A), I(q) (absolute intensity, 1/cm), sigma (uncertainty in I, 1/cm).
Header lines start with a '#'.
Rows containing 'nan' must be dropped.

Then, list every measured or known molecular and experimental quantity that is necessary to derive self-consistency constraints. Omit any quantity that can be derived from the small-angle X-ray data set. Only request one quantity per item- each item must have exactly one symbol. Respond ONLY with raw JSON, do not apply code fences: [{"name": ..., "symbol": ..., "units": ..., "why_needed": ...}]"""

DERIVE_PROMPT = """You derive self-consistency constraints on fitted SAXS model paramaters.
Using the provided data, find self-consistency constraints that a bilayer vesicle fit must satisfy. Use the provided values exactly. Never invent a measured value. Include all constraints, even those with an unkown quantity.
Make a bulleted list containing every self-consistency constraint, including subellets justyfing what must be satisfied. Every constraint will have an equation with labled variables.
"""
#we call this function whenever we want to make an api call.
#systemPrompt: prompt giving claude background instructions
#userPrompt: prompt telling claude what we want it to do
def apiCall(systemPrompt, userPrompt):
    message = client.messages.create(
        model = "claude-sonnet-5-5", #TODO: research best model
        max_tokens = 20000,
        system = systemPrompt, #TODO: research best system prompt
        messages = [{"role": "user", "content":userPrompt}]
        )
    print("stop reason:", message.stop_reason)
    print("usage:", message.usage)
    
    #append blocks from Claude's response to an empty string if they contain text. Then return the string
    returnText = "".join(block.text for block in message.content if block.type == "text")
    return returnText

def collect_answers(reply):
    answers = {} #will store the answers to each symbol here
    result = json.loads(reply) #result is a list of dictionaries, where each dictionary is a question from claude
    print("\nPlease answer a few questions about the molecule...")
    if isinstance(result, list):
        for item in result:
            symbol = item["symbol"]
            if symbol in answers:
                continue
            print(f"\n\n\n{item['name']} ({symbol}, {item['units']})\nImportance/Reason:\n{item['why_needed']}")
            answers[symbol] = input("\nEnter value (or 'unknown'): ").strip() or "unknown"
    
    return answers

def main():
    #first, check to see if user included SAXS file
    if(len(sys.argv) != 2):
        print("Usage: generateConstraints.py <file path>")
        sys.exit(1) #exit with error
    
    #load file
    path = Path(sys.argv[1]).expanduser()
    
    if not path.exists():
        print("File not found")
        sys.exit(1) #exit with error
    
    data = path.read_text()
    userPrompt = f"{ASK_PROMPT}\n\n<data>\n\n{data}\n\n</data>"

    reply = apiCall(SYSTEM_PROMPT, userPrompt)
    Path("questions.json").write_text(reply) #write the output to a file. MAKE SURE TO STORE FILE SOMEWHERE! THIS WILL OVERWRITE constraints.txt!
    print(reply)

    userAnswers = collect_answers(reply)
    userPrompt = f"{DERIVE_PROMPT}\n\n<data>\n\n{userAnswers}\n\n</data>"
    
    reply = apiCall(SYSTEM_PROMPT, userPrompt)
    print(reply)
    Path("constraints.txt").write_text(reply)
    
if __name__ == "__main__":
    main()
