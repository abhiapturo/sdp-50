#TODO: Get rid of some of these imports that aren't used
import argparse
from bs4 import BeautifulSoup
import json
import sys
from pathlib import Path
from dotenv import load_dotenv
import anthropic
import base64

#creating anthropic object
load_dotenv() #loads API key
client = anthropic.Anthropic() #initiates client

#system prompt, giving claude background instructions on how to behave
#TODO: What can be added to the system prompt to avoid large user prompts? Can the LaTeX rules be added here?
SYSTEM_PROMPT = """You are an expert in small-angle X-ray scattering and self-consistency constraint derivation of bilayer vesicles. You are tasked with deriving self-consistency constraints given a SAXS dataset and measured values. Never invent or assume values."""

ASK_PROMPT = r"""You derive self-consistency constraints on fitted SAXS model paramaters. 
Before deriving anything, analyze the small-angle X-ray scattering data for useful information about self-consistency constraints.
Do not infer any data or perform any calculations.
The data set has columns q (1/A), I(q) (absolute intensity, 1/cm), sigma (uncertainty in I, 1/cm).
Header lines start with a '#'.
Rows containing 'nan' must be dropped.

Next, analyze the uploaded resources for context and methodology that may be useful in deriving self-consistency constraints.

Finally, list every measured or known molecular and experimental quantity that is necessary to derive self-consistency constraints. Omit any quantity that can be derived from provided data, or other measured quantities (electron densities, volume fractions, contrasts, scattering length densities, etc. Instead, list the measurements needed to calculate these). Only request one quantity per item- each item must have exactly one symbol. Include all values provided by the user. 
Include a LaTeX formatted version of each symbol. Inline sybmols go betwen single dollar sings: $V_{L}$, $\rho_{\text{solv}}$, etc.
Respond ONLY with raw JSON, do not apply code fences: [{"name": ..., "symbol": ..., "symbol_latex": ..., "units": ..., "status": "provided" or "missing", "value": <provided value> or null, "why_needed": ...}]"""

DERIVE_PROMPT = r"""You derive self-consistency constraints on fitted SAXS model paramaters.
Using the provided data, find self-consistency constraints that a bilayer vesicle fit must satisfy. Use the provided values exactly. Never invent a measured value. Include all constraints, even those with an unkown quantity.
Make a bulleted list containing every self-consistency constraint, including subellets justyfing what must be satisfied. Every constraint will have an equation with labled variables.
Write every symbol, variable, and equation in LaTex. Inline symbols go between single dollar signs: $V_{L}$, $\rho_{\text{solv}}$, $n_{C}$, etc. Standalone equations go on their own line between double dollar signs: $$A_{L} = \frac{2V_{L}}{D_{B}}$$. Do NOT use LaTeX enviornments such as \begin{align} or \begin{equation}. Do not use dollar signs for anything other than math.
"""
#we call this function whenever we want to make an api call.
#systemPrompt: prompt giving claude background instructions
#userPrompt: prompt telling claude what we want it to do
def apiCall(systemPrompt, userPrompt):
    with client.messages.stream(
        model = "claude-sonnet-5-5", #TODO: research best model
        max_tokens = 32000,
        system = systemPrompt, #TODO: research best system prompt
        messages = [{"role": "user", "content":userPrompt}]
        ) as stream:
            for text in stream.text_stream:
                print(text, end="", flush=True)
            message = stream.get_final_message()
    print("\nstop reason:", message.stop_reason)
    print("\nusage:", message.usage)

    #append blocks from Claude's response to an empty string if they contain text. Then return the string
    returnText = "".join(block.text for block in message.content if block.type == "text")
    return returnText

def resourceParser(resource):
    name = resource.name.lower() #file name
    value = resource.getvalue() #raw data
    
    #we only support PDFs as of right now
    if name.endswith(".pdf"):
        data = base64.standard_b64encode(value).decode()
        return{"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": data}, "title": name}
    

def askStep(content):
    c = content + [{"type": "text", "text":ASK_PROMPT}]
    reply = apiCall(SYSTEM_PROMPT, c)
    return json.loads(reply) #make sure this is raw json, claude sometimes adds random prefixes, suffixes, code fences, etc

def deriveStep(content):
    c = content + [{"type": "text", "text": DERIVE_PROMPT}]
    reply = apiCall(SYSTEM_PROMPT, c)
    return reply #returning a bulleted list. format it when we are ready to continue the pipeline
