import shutil
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import Request, urlopen

SOURCES = {
    'financial.xlsx': 'https://download.microsoft.com/download/1/4/E/14EDED28-6C58-4055-A65C-23B4DA81C4DE/Financial%20Sample.xlsx',
}

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'


def fetch(name):
    """Cache the official input locally. Failed downloads leave no cached file."""
    data_dir = DATA
    target = data_dir / name
    if target.is_file():
        return target
    data_dir.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=data_dir, delete=False) as tmp:
        temporary = Path(tmp.name)
        try:
            request = Request(SOURCES[name], headers={'User-Agent': 'AnalyticsPortfolio/1.0'})
            with urlopen(request, timeout=90) as response:
                shutil.copyfileobj(response, tmp)
        except BaseException:
            temporary.unlink(missing_ok=True)
            raise
    temporary.replace(target)
    return target


if __name__ == '__main__':
    for filename in SOURCES:
        print(fetch(filename))
