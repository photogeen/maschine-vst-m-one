"""Extract the DSP portions of Fullban's pinned MPC front end. Keep the upstream file intact."""
from pathlib import Path
src=Path('upstream/mone.cpp').read_text().splitlines(True)
def lines(a,b):return ''.join(src[a-1:b])
s=lines(1,3)+lines(18,19)+lines(21,83)+lines(85,99)+'''
    char root[1024];
    snprintf(root,sizeof root,"%s/Banks",resources);
'''+lines(120,160)+lines(223,224)+lines(260,320)+lines(334,339)+lines(358,384)+lines(391,394)+lines(418,420)+lines(427,474)+lines(590,622)+lines(743,748)+lines(751,751)+lines(754,755)+lines(762,782)+'''    return m;
}
'''+lines(786,786)+lines(795,804)+lines(810,819)+lines(1287,1324)
s=s.replace('void lib_scan()','void lib_scan(const char* resources)').replace('m->pos += kStep','m->pos += m->step').replace('double pos =','double step = kStep;\n    double pos =').replace('select_sound(m);','')
Path('core.inc').write_text(s)
