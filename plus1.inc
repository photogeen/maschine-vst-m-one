// SPDX-License-Identifier: GPL-3.0-or-later
// Optional Plus+1 board. The card, firmware and samples stay in Resources/Plus1.
// Match the supported board revision before interpreting its compact tables.
namespace plus1 {
bool read(const char* root,const char* file,void* dest,size_t size,uint32_t expected) {
    char path[1200];
    snprintf(path,sizeof path,"%s/Plus1/%s",root,file);
    FILE* f=fopen(path,"rb");
    if(!f)return false;
    bool ok=fread(dest,1,size,f)==size && fgetc(f)==EOF && !ferror(f);
    fclose(f);
    if(!ok)return false;
    uint32_t crc=~0u;
    for(size_t i=0;i<size;i++){
        crc^=static_cast<uint8_t*>(dest)[i];
        for(int j=0;j<8;j++)crc=(crc>>1)^(0xedb88320u & (0u-(crc&1)));
    }
    return ~crc==expected;
}
bool load(const char* root,m1load::Rom& rom,Library& bank) {
    std::vector<uint8_t> card(32768);
    if(!read(root,"plus+1_prog_card.bin",card.data(),card.size(),0xc31b3bce))return false;
    std::vector<uint8_t> low(65536),high(65536),os(131072);
    if(!read(root,"plus+1_lsb.bin",low.data(),low.size(),0x13a2add2) ||
       !read(root,"plus+1_msb.bin",high.data(),high.size(),0xce6d8473))return false;
    for(size_t i=0;i<low.size();i++){os[i*2]=low[i];os[i*2+1]=high[i];}
    constexpr uint32_t base=0x200000;
    if(rom.pcmWords!=base)return false;
    std::vector<int16_t> pcm(base);
    const uint32_t crc[]={0x19fc1c37,0xbb272f7e,0x65eb825d,0xff8d6307};
    for(int i=0;i<4;i++){
        char file[16];snprintf(file,sizeof file,"U%d.bin",201+i);
        if(!read(root,file,pcm.data()+i*524288,1048576,crc[i]))return false;
    }
    // Board pointers are relative to the Plus+1 data segment. Samples use
    // an absolute end address and two backward distances, in 16-bit words.
    auto word=[](const uint8_t* p){return p[0]+256u*p[1];};
    auto sample=[&](auto& s,const uint8_t* r,unsigned offset){
        unsigned end=word(r+4)+(r[6]<<16);
        if(end<0x400000 || end+offset>=0x600000)return false;
        end=end-0x400000+offset;
        if(word(r)>end || word(r+2)>end)return false;
        s.end=base+end;s.start=s.end-word(r);s.loop=s.end-word(r+2);
        s.flags=(r[7]&4)?1:0;s.tune128=0;
        return true;
    };
    const auto* ds=os.data()+0x17150;
    int n=rom.nSplits;
    for(int i=0;i<46;i++){
        const auto* rec=os.data()+0x1dc44+(100+i)*14;
        auto& m=rom.ms[100+i];
        m.first=n;m.count=rec[3];m.dwgs=rec[2]==2;
        memcpy(m.name,rec+4,10);m.name[10]=0;
        if(word(rec)+8*m.count>0x6af4 || n+m.count>807)return false;
        for(int j=0;j<m.count;j++){
            const auto* k=ds+word(rec)+8*j;
            if(word(k)+8>0x5d14)return false;
            auto& s=rom.splits[n++];
            if(!sample(s,ds+word(k),m.dwgs?(i-43)*0x3fc:0))return false;
            s.top=k[2];s.pan=k[3];s.tune=int8_t(k[4]);s.root=k[5]&127;
            if(k[5]&128)s.flags|=2;
            s.level=int8_t(k[6]);s.cutoff=int8_t(k[7]);s.decay=0;
        }
    }
    for(int i=0;i<45;i++)
        if(!sample(rom.drums[45+i],ds+0x5bac+8*i,0))return false;

    bank.flags=3;
    memcpy(bank.prog,card.data()+13641,sizeof bank.prog);
    memcpy(bank.combi,card.data()+1241,sizeof bank.combi);
    for(int i=0;i<100;i++){
        auto* p=bank.prog+i*143;
        if(p[10]!=2){
            for(int j=0;j<=int(p[10]==1);j++){
                auto& index=p[12+2*j];
                if(p[11]&(0x10<<(2*j))){
                    if(index>=46)return false;
                    index+=100;
                }
            }
        }
        for(int j=0;j<8;j++){
            auto& id=bank.combi[i*124+36+j*11];
            if(id<100 || id>199)return false;
            id-=100;
        }
    }
    // Convert the 10-byte card instruments to the 7-byte M1 keymap.
    for(int i=0;i<120;i++){
        auto* r=card.data()+41+10*i;
        auto* k=bank.kits+7*i;
        if(r[0]==255)continue;
        k[0]=r[0]>=100?r[0]-100+45:r[0]+1;
        k[1]=r[2];k[2]=r[3];k[3]=r[4];k[4]=r[6];k[5]=r[8];
    }
    auto* out=static_cast<int16_t*>(realloc(rom.pcm,2*base*sizeof(int16_t)));
    if(!out)return false;
    memcpy(out+base,pcm.data(),base*sizeof(int16_t));
    rom.pcm=out;rom.pcmWords=base*2;rom.nSplits=n;rom.nDrums=89;
    return true;
}
}
