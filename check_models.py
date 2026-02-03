import google.generativeai as genai
import os

os.environ["GOOGLE_API_KEY"] = "AIzaSyCah-dMnBArWOxmPt3ZNAqTxgw71i3OEKk"
genai.configure(api_key=os.environ["GOOGLE_API_KEY"])

print("Listing available models...")
with open("models.txt", "w") as f:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            f.write(m.name + "\n")
            print(m.name)
