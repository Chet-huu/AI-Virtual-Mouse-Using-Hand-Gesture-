def do_not_generate_docs(fn=None):
    return fn

def do_not_doc_inheritable(fn=None):
    return fn

def doc(inherit=False):
    def wrap(fn):
        return fn
    return wrap
