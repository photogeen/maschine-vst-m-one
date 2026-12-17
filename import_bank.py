"""Convert a personal M1 ALL DATA message to an additional M-ONE library bank."""
import argparse
from pathlib import Path

def convert(data):
    for start in range(len(data)-8):
        if (data[start:start+2]!=b'\xf0\x42' or data[start+2] & 240 != 48
            or data[start+3:start+5]!=b'\x19\x50'):
            continue
        end=data.find(b'\xf7',start+8)
        if end<0:continue
        packed=data[start+8:end]
        if len(packed)//8*7<27561 or max(packed)>127:continue
        raw=bytearray()
        for i in range(0,len(packed)-7,8):
            raw.extend(packed[i+j+1]|(((packed[i]>>j)&1)<<7) for j in range(7))
        return b'M1B1\x03\0\0\0'+raw[13261:27561]+raw[861:13261]+raw[21:861]
    raise ValueError('Expected a complete M1 ALL DATA SysEx message')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    if args.output.suffix!='.m1b':parser.error('Use a .m1b filename')
    result=convert(args.source.read_bytes())
    with args.output.open('xb') as f:f.write(result)
