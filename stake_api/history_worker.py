import json
import sys
from .history import HistoricalPreview, PreviewError
if __name__=="__main__":
    try:
        result=HistoricalPreview().preview(json.load(sys.stdin)["id"])
        print(json.dumps(result,allow_nan=False))
    except (PreviewError,ValueError,KeyError):
        sys.exit(1)
