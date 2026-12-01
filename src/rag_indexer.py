from pathlib import Path
import hashlib
import os
from dotenv import load_dotenv
import sys

RAIZ = Path(__file__).resolve().parents[1]
load_dotenv(RAIZ / '.env')
if os.getenv('GEMINI_API_KEY') and not os.getenv('GOOGLE_API_KEY'):
    os.environ['GOOGLE_API_KEY'] = os.environ['GEMINI_API_KEY']

def cargar_vectorstore(persist_directory=None, simulado=True):
    from langchain_core.embeddings import DeterministicFakeEmbedding
    from langchain_chroma import Chroma
    # Separar los índices para no mezclar embeddings reales y simulados.
    if simulado:
        embeddings = DeterministicFakeEmbedding(size=768)
    else:
        from langchain_google_genai import GoogleGenerativeAIEmbeddings
        embeddings = GoogleGenerativeAIEmbeddings(model=os.getenv('GEMINI_EMBEDDING_MODEL', 'models/gemini-embedding-001'))
    carpeta = persist_directory or RAIZ / ('indice_simulado' if simulado else 'indice_gate2')
    return Chroma(collection_name='proyectos', persist_directory=str(carpeta), embedding_function=embeddings)

def verificar_integridad(chunks):
    textos = [d.page_content for d in chunks]
    if not textos or any(not t.strip() for t in textos) or len(textos) != len(set(textos)):
        raise ValueError('Corpus vacío o con fragmentos duplicados')

def eliminar_por_ids(vectorstore, ids_a_borrar):
    if ids_a_borrar:
        vectorstore.delete(ids=ids_a_borrar)

def actualizar_chunks(vectorstore, chunks):
    # IDs por fuente y contenido --> solo se agregan fragmentos nuevos.
    if chunks:
        verificar_integridad(chunks)
    ids = [hashlib.sha256((d.metadata['fuente'] + '\n' + d.page_content).encode()).hexdigest() for d in chunks]
    existentes = set(vectorstore.get()['ids'])
    nuevos = [(i, d) for i, d in zip(ids, chunks) if i not in existentes]
    if nuevos:
        vectorstore.add_documents([d for i, d in nuevos], ids=[i for i, d in nuevos])
    obsoletos = existentes - set(ids)
    eliminar_por_ids(vectorstore, list(obsoletos))
    return {'agregados': len(nuevos), 'eliminados': len(obsoletos), 'total': len(ids)}


def indexar_corpus(vectorstore, carpeta=RAIZ / 'corpus'):
    from langchain_core.documents import Document
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    carpeta = Path(carpeta)
    if not carpeta.is_dir():
        raise FileNotFoundError('No existe la carpeta del corpus')
    splitter = RecursiveCharacterTextSplitter(chunk_size=200, chunk_overlap=30)
    documentos = []
    for p in sorted(carpeta.glob('*.txt')):
        texto = p.read_text(encoding='utf-8').strip()
        if texto:
            documentos.append(Document(page_content=texto, metadata={'fuente': p.name}))
    return actualizar_chunks(vectorstore, splitter.split_documents(documentos))


def buscar_similares(vectorstore, pregunta, k=2):
    return vectorstore.as_retriever(search_kwargs={'k': k}).invoke(pregunta)

def formatear_contexto(chunks):
    lineas, citas = [], {}
    for i, doc in enumerate(chunks, 1):
        citas[i] = doc.metadata['fuente']
        lineas.append(f'[{i}] {doc.page_content}')
    return '\n\n'.join(lineas), citas

if __name__ == '__main__':
    print(indexar_corpus(cargar_vectorstore(simulado='--real' not in sys.argv)))
