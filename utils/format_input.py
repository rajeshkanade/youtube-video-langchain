
def format_input(retriver, question) : 
    return {
        "context" : retriver.invoke(question),
        "question" : question
    }