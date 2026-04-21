from langchain_text_splitters import RecursiveCharacterTextSplitter

def split_text(text: str, language: str = "english"):
    try:
        if language.lower() == "hindi":
            separators = ["\n\n", "\n", "।", ".", " "]
        else:
            separators = ["\n\n", "\n", ".", " "]

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=separators
        )

        return splitter.split_text(text)

    except Exception as e:
        return str(e)