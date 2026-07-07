import os
import yaml
import pandas as pd
from pprint import pprint
from dotenv import load_dotenv
from openai import OpenAI

def load_options(path):
    with open(path, "r") as f:
        options = yaml.safe_load(f)

    return options


load_dotenv()
options = load_options("options.yaml")
client = OpenAI(base_url=options["base_url"]) 


def load_data(_dir="./data"):
    dataset = []
    for file in os.listdir(_dir):
        # Ever file name represents the tab name
        tab = os.path.splitext(file)[0]
        # Read csv as lines
        lines = open(os.path.join(_dir, file)).readlines()
        # Skip csv header
        lines = lines[1:]
        # Prepend tab name to each entry
        lines = [tab + "," + l for l in lines]
        # Append line to dataset
        dataset += lines

    return dataset


def get_embedding(text, emb_model):
    text = text.replace("\n", " ")
    return client.embeddings.create(input=[text], model=emb_model).data[0].embedding


def cosine_similarity(a, b):
    dp = sum([x * y for x, y in zip(a, b)])
    norm_a = sum([x ** 2 for x in a]) ** 0.5
    norm_b = sum([x ** 2 for x in b]) ** 0.5
    return dp / (norm_a * norm_b)


def retrieve(query, vec_db, top_n=3):
    query_embedding = get_embedding(query, options["embedding_model"])
    sims = []
    for chunk, embedding in vec_db.itertuples(index=False, name=None):
        sim = cosine_similarity(query_embedding, embedding)
        sims.append((chunk, sim))

    sims.sort(key=lambda x: x[1], reverse=True)
    return sims[:top_n]


def build_vec_db(dataset):
    vec_db = []
    for i, chunk in enumerate(dataset):
        embedding = get_embedding(chunk, options["embedding_model"])
        vec_db.append((chunk, embedding))
        if ((i + 1) % 100) == 0:
            print(f"Added chunk {i + 1}/{len(dataset)} to the database")

    return vec_db


def load_vec_db(filename):
    if os.path.exists(filename):
        db = pd.read_parquet(filename)
        return db

    return None


def save_vec_db(vec_db, filename):
    df = pd.DataFrame(vec_db)

    df.to_parquet(filename)
    return df


if __name__ == "__main__":
    vec_db_fn = options["vec_db_filename"]
    VECTOR_DB = load_vec_db(vec_db_fn) # dataframe if found, otherwise None
    if VECTOR_DB is None:
        dataset = load_data()
        VECTOR_DB = build_vec_db(dataset) # returns a list of tuples
        VECTOR_DB = save_vec_db(VECTOR_DB, vec_db_fn) # returns a dataframe

    prompt = '''You are a helpful advancements chatbot.
Use only the following pieces of context to answer the question.
All information is structured in csv as following:
Tab,#,Advancement Name,Description,Parent,Actual Requirements,Hidden?,Notes
Structure your response as follows: **Advancement name**: Description (Tab) 
Don't make up any new information.
'''

    chat = [
        {
            "role": "system",
            "content": prompt
        }
    ]
    
    while True:
        inp = input("Ask a question about BlazeAndCave's datapack: ")
        if inp.lower() == "quit":
            print("Exiting...")
            break

        ret = retrieve(inp, VECTOR_DB, 10)

        print("Retrieved knowledge:")
        for chunk, sim in ret:
            print(f"\t (similarity: {sim:.2f}) {chunk}")

        inp_ctx = f'''
Context: {'\n'.join([f' - {chunk}' for chunk, _ in ret])}
Question: {inp}
'''

        if len(chat) >= 2:
            chat.pop() # Remove previous context

        chat.append({
            "role": "user",
            "content": inp_ctx
        })

        stream = client.responses.create(input=chat, model=options["model"], stream=True)
        for event in stream:
            if event.type == "response.output_text.delta": 
                print(event.delta, flush=True, end="") # print response chunks
            elif event.type == "response.output_text.done":
                print("\n")
            elif event.type == "response.done":
                break
