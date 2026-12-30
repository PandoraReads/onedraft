"""Local face bounds only. No identity, frame files, remote services or extra dependencies."""
import json
import math
from pathlib import Path
import subprocess
import sys

# macOS provides Vision and AVFoundation even on systems without Xcode.
_VISION = r"""
ObjC.import("CoreMedia");
ObjC.import("CoreGraphics");
ObjC.import("Vision");
ObjC.import("AVFoundation");
function run(argv) {
    const source=$.NSClassFromString("AVAsset").assetWithURL($.NSURL.fileURLWithPath($(argv[0])));
    const reader=$.NSClassFromString("AVAssetImageGenerator").assetImageGeneratorWithAsset(source);
    reader.appliesPreferredTrackTransform=true;
    reader.maximumSize=$.CGSizeMake(512,512);
    reader.requestedTimeToleranceBefore=$.CMTimeMakeWithSeconds(.08,600);
    reader.requestedTimeToleranceAfter=$.CMTimeMakeWithSeconds(.08,600);
    const handler=$.NSClassFromString("VNSequenceRequestHandler").alloc.init;
    function sample(seconds) {
        const time=$.CMTimeMakeWithSeconds(seconds,600);
        const img=reader.copyCGImageAtTimeActualTimeError(time,Ref(),Ref());
        if (!img) return [];
        const detector=$.NSClassFromString("VNDetectFaceRectanglesRequest").alloc.init;
        if (!handler.performRequestsOnCGImageError($.NSArray.arrayWithObject(detector),img,Ref())) return [];
        const faces=detector.results;
        const aspect=$.CGImageGetWidth(img)/$.CGImageGetHeight(img);
        const target=Number(argv[2])||aspect;
        const w=Math.min(1,aspect/target), h=Math.min(1,target/aspect);
        return Array.from({length:Number(faces.count)},(_,i)=>{
            const box=faces.objectAtIndex(i).boundingBox;
            const x=box.origin.x, y=1-box.origin.y;
            return [(1-w)/2+w*x,(1-h)/2+h*(y-box.size.height),
                    (1-w)/2+w*(x+box.size.width),(1-h)/2+h*y];
        });
    }
    return JSON.stringify(JSON.parse(argv[1]).map(sample));
}
"""


def detect(path,times,aspect=0):
    if not path or not times or sys.platform!="darwin" or not Path(path).is_file():
        return []
    try:
        result=subprocess.run(["/usr/bin/osascript","-l","JavaScript","-e",_VISION,"--",
                               str(Path(path).resolve()),json.dumps(times),str(aspect)],
                              capture_output=True,text=True,timeout=10+len(times)*.25,check=True)
        values=json.loads(result.stdout)
        if len(values)==len(times) and all(len(b)==4 and all(math.isfinite(n) for n in b)
                                           for faces in values for b in faces):
            return values
    except (OSError,subprocess.SubprocessError,ValueError,TypeError):
        pass
    return []


def source_time(cuts,t):
    for cut in cuts:
        speed=cut.get("speed",1)
        length=(cut["src_end"]-cut["src_start"])/speed
        if t<length:
            return round(cut["src_start"]+t*speed,5)
        t-=length
    return max(0,cuts[-1]["src_end"]-.04) if cuts else t


def protect(box,zoom):
    x,y,r,b=box
    dx,dy=max(.03,(r-x)*.17),max(.03,(b-y)*.20)
    return [min(x,.5+(x-.5)*zoom)-dx,min(y,.5+(y-.5)*zoom)-dy*1.55,
            max(r,.5+(r-.5)*zoom)+dx,max(b,.5+(b-.5)*zoom)+dy]
