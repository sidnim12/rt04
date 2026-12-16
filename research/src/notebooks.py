"""Execute analysis notebooks in the active environment from repository root."""
import sys
from pathlib import Path
import nbformat
from nbclient import NotebookClient

def main():
    for path in sorted(Path('research').glob('[0-9][0-9]_*.ipynb')):
        if path.name=='01_data_exploration.ipynb':
            continue
        print(path,flush=True)
        book=nbformat.reads(path.read_text(encoding='utf-8-sig'),as_version=4)
        client=NotebookClient(book,kernel_name='python3',timeout=120)
        client.create_kernel_manager()
        client.km.kernel_spec.argv[0]=sys.executable
        client.execute()
        nbformat.write(book,path)

if __name__=='__main__':
    main()
