// SPDX-License-Identifier: GPL-3.0-or-later
// CreativeCave Maschine+ adaptation of Fullban's M-One.
#include "core.inc"
struct Library {
    unsigned char flags, prog[14300], combi[12400], kits[840];
};
#include "plus1.inc"
struct Bank { char title[110]; int start, count; Library* data; bool combi; };
struct Slot { int bank, index; char name[16]; };
struct Catalogue {
    std::vector<Bank> banks;
    std::vector<Slot> slots;
    Library expansion{};
    bool plus=false;
    std::vector<Library> files;
    void add(const char* label,Library* data,bool combi,int count) {
        Bank b={};
        snprintf(b.title,sizeof b.title,"%s",label);
        for(char& c:b.title) if(c>0 && c<32)c=' ';
        b.start=slots.size(); b.count=count;b.data=data;b.combi=combi;
        const uint8_t* src=combi?(data?data->combi:fac_combis()):(data?data->prog:fac_progs());
        for(int i=0;i<count;i++){
            Slot s={(int)banks.size(),i,{}};
            name_of(src+i*(combi?124:143),s.name);
            if(!*s.name)snprintf(s.name,sizeof s.name,"%s",g_rom?"Untitled":"NO M1 ROMS");
            slots.push_back(s);
        }
        banks.push_back(b);
    }
    Catalogue(){
        build_table();
        Dl_info info{};char base[1024]={};
        if(dladdr((void*)lib_anchor,&info)&&info.dli_fname){
            snprintf(base,sizeof base,"%s",info.dli_fname);
            char* slash=strrchr(base,'/');
            if(slash)snprintf(slash,base+sizeof base-slash,"/../Resources");
        }
        char roms[1100];snprintf(roms,sizeof roms,"%s/ROMs",base);
        g_rom=m1load::load(roms,g_romErr,sizeof g_romErr);
        if(!g_rom)fprintf(stderr,"M-ONE: %s\n",g_romErr);
#ifdef MONE_TEST_ONLY
        if(!g_rom){
            g_rom=(m1load::Rom*)calloc(1,sizeof(m1load::Rom));
            g_rom->pcmWords=1u<<21;
            g_rom->pcm=(int16_t*)calloc(g_rom->pcmWords+64,2);
            g_rom->nSplits=g_rom->nDrums=1;
            for(int i=0;i<256;i++)g_rom->velCurve[i]=i*256;
        }
#endif
        add(g_rom?"Factory P":"NO M1 ROMS",nullptr,false,100);
        add(g_rom?"Factory C":"NO M1 ROMS C",nullptr,true,100);
        lib_scan(base);
        files.reserve(g_nBank);
        for(int a=0;a<g_nAuth;a++)for(int j=0;j<g_auth[a].count;j++){
            const LibBank& b=g_bank[g_auth[a].first+j];
            FILE* f=fopen(b.path,"rb");if(!f)continue;
            Library l={};unsigned char h[8]={};
            bool ok=fread(h,1,8,f)==8&&!memcmp(h,"M1B1",4)&&h[4]<=3&&fread(l.prog,1,sizeof l.prog,f)==sizeof l.prog;
            l.flags=h[4];
            if(ok&&(l.flags&1))ok=fread(l.combi,1,sizeof l.combi,f)==sizeof l.combi;
            if(ok&&(l.flags&2))ok=fread(l.kits,1,sizeof l.kits,f)==sizeof l.kits;
            fclose(f);if(!ok)continue;
            files.push_back(l);
            char title[110];snprintf(title,sizeof title,"%s / %s",g_auth[a].name,b.name);
            int n=100;
            if(!strcmp(title,"Fullban / Preview"))n=10;
            add(title,&files.back(),false,n);
            if(l.flags&1){strcat(title," C");add(title,&files.back(),true,100);}
        }
        plus=g_rom && plus1::load(base,*g_rom,expansion);
        if(plus){
            add("Plus+1 P",&expansion,false,100);
            add("Plus+1 C",&expansion,true,100);
        }
    }
    ~Catalogue(){free(g_bank);if(g_rom)m1load::release(g_rom);}
};
Catalogue& catalog(){static Catalogue c;return c;}
struct Voice {
    MOne* m;
    int values[40]={},program=-1;
    bool reload=false,dirty=false;
    void commit(){
        if(!dirty||!m||m->noRom||program<0)return;
        dirty=false;
        if(reload){
            const auto& s=catalog().slots[program];
            auto& b=catalog().banks[s.bank];
            m->mode=b.combi;m->program=m->combi=s.index;
            m->libSrc=b.data!=nullptr;m->libLoaded=b.data?s.bank:-1;
            if(b.data){
                m->libFlags=b.data->flags;
                memcpy(m->libProgs,b.data->prog,sizeof m->libProgs);
                memcpy(m->libCombis,b.data->combi,sizeof m->libCombis);
                memcpy(m->libKits,b.data->kits,sizeof m->libKits);
            }
            m->eng.setExpansion(b.data==&catalog().expansion);
            m->eng.setKits(src_kits(m));
        }
        m->volDb=values[2];
        for(int i=0;i<7;i++)m->macro[i]=values[i+6];
        m->macro[kFxAmt]=values[5];
        apply_macros(m,0);
        if(reload){
            m->eng.setKeepFx(true);
            if(m->mode)m->eng.selectCombi(m->combi);else m->eng.selectProgram(m->program);
            m->eng.setKeepFx(false);
        }
        m->eng.setBypassFx(!values[4]);
        auto* fx=m->fxUser;
        uint8_t before[25];memcpy(before,fx,25);
        memcpy(fx,stored_fx(m),25);
        if(values[16])fx[8]=(fx[8]&~16)|(values[16]==2?16:0);
        for(int k=0;k<2;k++){
            int t=values[17+k*2]-1,on=values[18+k*2],mask=k?12:3;
            if(t>=0&&t<33&&t!=fx[k]){
                fx[k]=t;memcpy(fx+9+8*k,m->fxDef[t],8);
                fx[8]|=mask;
                if(!fx[2+2*k]&&!fx[3+2*k])fx[2+2*k]=fx[3+2*k]=30;
            }
            if(on)fx[8]=(fx[8]&~mask)|(on==2?mask:0);
            for(int j=0;j<8;j++){
                int x=values[24+k*8+j]-1;
                if(x<0)continue;
                if(j>=6)fx[2+2*k+j-6]=x;
                else if(fx[k]<33){
                    const Kn& d=kKn[fx[k]][j];
                    if(d.kind!=kNone)kn_set(fx+9+8*k,d,d.lo+(int)lround(x*(d.hi-d.lo)/100.));
                }
            }
        }
        fx_apply(m,reload||memcmp(before,fx,2)||((before[8]^fx[8])&16));
        reload=false;
    }
};
}
extern "C" {
int mo_plus(){return catalog().plus;}
int mo_banks(){return catalog().banks.size();}
int mo_count(){return catalog().slots.size();}
int mo_start(int b){return b==mo_banks()?mo_count():catalog().banks[b].start;}
const char* mo_bank_name(int b){return catalog().banks[b].title;}
const char* mo_name(int p){return catalog().slots[p].name;}
void mo_label(int program,int id,int type,int value,char* buf){
    auto& s=catalog().slots[program];
    auto& b=catalog().banks[s.bank];
    const uint8_t* src=b.combi?(b.data?b.data->combi:fac_combis()):(b.data?b.data->prog:fac_progs());
    const uint8_t* fx=src+s.index*(b.combi?124:143)+(b.combi?11:38);
    if(!g_rom&&!b.data){snprintf(buf,64,"NO ROM");return;}
    if(id==16){snprintf(buf,64,"%s",fx[8]&16?"Serial":"Parallel");return;}
    int k=id>=24?(id-24)/8:(id-17)/2;
    int t=type?type-1:std::min<int>(33,fx[k]);
    if(id==17||id==19){snprintf(buf,64,"%s",kFxName[t]);return;}
    if(id==18||id==20){snprintf(buf,64,"%s",((type&&t!=fx[k])||(fx[8]&(k?12:3)))?"On":"Off");return;}
    int j=(id-24)%8;
    if(j>=6){
        int mix=fx[2+2*k+j-6];
        if(type&&t!=fx[k]&&!fx[2+2*k]&&!fx[3+2*k])mix=30;
        snprintf(buf,64,"%d%%",value?value-1:mix);return;
    }
    if(t>=33||kKn[t][j].kind==kNone){snprintf(buf,64,"--");return;}
    const Kn& d=kKn[t][j];
    if(!value&&type&&t!=fx[k]){snprintf(buf,64,"%s",d.name);return;}
    uint8_t block[8];memcpy(block,fx+9+8*k,8);
    if(value)kn_set(block,d,d.lo+(int)lround((value-1)*(d.hi-d.lo)/100.));
    char text[32];kn_text(block,d,text,32);snprintf(buf,64,"%.7s %.8s",d.name,text);
}
Voice* mo_new(){catalog();return new Voice{(MOne*)create(nullptr)};}
void mo_drop(Voice* v){destroy(v->m);delete v;}
void mo_newrate(Voice*v,double rate){if(v->m){v->m->step=31250./rate;v->m->pos=kHalf;v->m->have=0;}}
void mo_choose(Voice*v,int p){v->program=p;v->reload=v->dirty=true;}
void mo_set(Voice*v,int i,int x){v->values[i]=x;v->dirty=true;}
void mo_midi(Voice*v,const uint8_t*m){v->commit();if(v->m)midi(v->m,m,3);}
void mo_render(Voice*v,float*l,float*r,int n){
    v->commit();int16_t tmp[256];
    if(!v->m||v->m->noRom){memset(l,0,n*4);memset(r,0,n*4);return;}
    float pan=v->values[21]*.01f,width=v->values[23]*.01f;
    while(n){
        int size=std::min(n,128);render(v->m,tmp,size);
        for(int i=0;i<size;i++){
            float mid=(tmp[2*i]+tmp[2*i+1])/65536.f,side=(tmp[2*i]-tmp[2*i+1])*width/65536.f;
            *l++=(mid+side)*std::min(1.f,1-pan);*r++=(mid-side)*std::min(1.f,1+pan);
        }
        n-=size;
    }
}
}

// Zig's glibc cross-link omits crtbeginS's .fini_array hook. Run only
// this DSO's registered C++ destructors before dlclose unmaps their code.
#if defined(__linux__) && defined(__GLIBC__)
extern "C" void* __dso_handle;
extern "C" void __cxa_finalize(void*);
__attribute__((destructor)) static void finalize_mone_module() {
    __cxa_finalize(&__dso_handle);
}
#endif
