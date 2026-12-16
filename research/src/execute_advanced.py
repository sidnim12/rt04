"""Execute only the second-stage notebooks. Preserve prior notebook outputs."""
from pathlib import Path
import sys
import nbformat
from nbclient import NotebookClient

def main():
    for path in sorted(Path('research').glob('??_*.ipynb')):
        if int(path.name[:2])<13:
            continue
        print(path,flush=True)
        book=nbformat.read(path,as_version=4)
        runner=NotebookClient(book,kernel_name='python3',timeout=120)
        runner.create_kernel_manager()
        runner.km.kernel_spec.argv[0]=sys.executable
        runner.execute()
        nbformat.write(book,path)

if __name__=='__main__':
    main()
