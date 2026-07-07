# Simple Local RAG

Minimal implementation of a Retrieval Augmented Generation system using the [BlazeAndCave's datapack](https://modrinth.com/datapack/blazeandcaves-advancements-pack) documentation for easily searching through the ~1200 advancements.

## Getting Started
- Clone this repository: 
```
git clone https://github.com/ill-usion/simple-local-rag.git
```
- Navigate to the respository's directory:
```
cd simple-local-rag
``` 
- (optional) Create and activate a python virtual environment:
```
python -m venv .venv
source ./.venv/bin/activate
```
- Install python dependencies:
```
pip install -r requirements.txt
```
- Create a `.env` file and add your OpenAI key:
```
echo "OPENAI_API_KEY=<your key>" > .env
```
- Edit `options.yaml`. Change the model name, embedding model, and base_url.
- Run the main program:
```
python main.py
```
On the first run, the program should start embedding the line contents of each file inside `./data` and output a file `embeddings.parquet`. This is used to skip the embedding part in future runs. 


## Processing Your Own Data
- Go to the [BlazeAndCave's documentation page](https://docs.google.com/spreadsheets/d/1_DwKEZ0vqCOp2POhiOVSoMVeVNpU1WNPzk0L8qR_y2s/edit?gid=0#gid=0)
- Navigate to `File > Download > Microsoft Excel (.xlsx)`
- Drag the downloaded xlsx file to this repository's directory
- Run `preprocess.ipynb`

Assuming `data` directory is missing, a new directory with that name should appear with a bunch of csv files representing each advancement tab.

## Resources
- https://huggingface.co/blog/ngxson/make-your-own-rag
- https://developers.openai.com/api/docs/guides/embeddings
- https://developers.openai.com/api/reference/python
- https://docs.google.com/spreadsheets/d/1_DwKEZ0vqCOp2POhiOVSoMVeVNpU1WNPzk0L8qR_y2s/edit?gid=0#gid=0