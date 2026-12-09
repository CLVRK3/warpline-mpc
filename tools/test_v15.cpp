// Warpline 1.5 test: the SD card browser (FILES panel) and the table names; prints what it checks, exits 1 on a failure.
//   g++ -std=c++17 -O1 -g -fsanitize=address -I<sdk>/framework tools/test_v15.cpp -o test_v15 -ldl
//   WARPLINE_FILE_ROOT=<folder> ASAN_OPTIONS=detect_leaks=0 ./test_v15 build/native/warpline.so
// The folder: Samples/{Drums/Kick 01.wav, Many/Tone 00..11.wav, Vox Ah.wav, broken.wav}, Tables/Saw Morph.wav,
// notes.txt and a hidden .hidden folder (any WAVs will do; the names are what the checks look for).
#include "mpc_vst2_abi.h"
#include <dlfcn.h>
#include <cstdio>
#include <cstring>
#include <cmath>
#include <string>
#include <vector>
#include <map>
#include <thread>
#include <chrono>
#include <fstream>
#include <sstream>
static VstTimeInfo ti{};
static bool playing=false; static double ppq=0;
static VstIntPtr host(AEffect*, VstInt32 op, VstInt32, VstIntPtr, void*, float){
  if(op==audioMasterGetTime){ ti.sampleRate=44100; ti.tempo=120; ti.ppqPos=ppq;
    ti.flags=kVstTempoValid|kVstPpqPosValid|(playing?kVstTransportPlaying:0); return (VstIntPtr)&ti;}
  if(op==1) return 2400; return 0;}
AEffect* e; std::map<std::string,int> idx; const int B=128; float L[B],R[B]; float* outs[2]={L,R};
std::vector<VstMidiEvent> pend;
int P(const char* n){ auto it=idx.find(n); if(it==idx.end()){printf("NO PARAM %s\n",n); exit(1);} return it->second;}
void set(const char* n,float v){ e->setParameter(e,P(n),v);}
std::string disp(const char* n){ char b[256]={0}; e->dispatcher(e,effGetParamDisplay,P(n),0,b,0); return b;}
void midi(int s,int d1,int d2){ VstMidiEvent m{}; m.type=kVstMidiType; m.byteSize=sizeof m; m.midiData[0]=s;m.midiData[1]=d1;m.midiData[2]=d2; pend.push_back(m);}
std::vector<float> run(double secs){ std::vector<float> o; int n=(int)(secs*44100/B);
  for(int i=0;i<n;i++){ if(!pend.empty()){ std::vector<char> buf(sizeof(VstEvents)+pend.size()*sizeof(void*)); VstEvents* ev=(VstEvents*)buf.data(); ev->numEvents=pend.size(); for(size_t k=0;k<pend.size();k++) ev->events[k]=(VstEvent*)&pend[k]; e->dispatcher(e,effProcessEvents,0,0,ev,0); }
    e->processReplacing(e,nullptr,outs,B); pend.clear(); if(playing) ppq+=B/44100.0*2.0;
    for(int k=0;k<B;k++){ if(!std::isfinite(L[k])||!std::isfinite(R[k])){printf("NAN!\n");exit(1);} o.push_back(L[k]);} }
  return o;}
double rms(const std::vector<float>& v,size_t a,size_t b){ double s=0; for(size_t i=a;i<b&&i<v.size();i++) s+=v[i]*v[i]; return std::sqrt(s/std::max<size_t>(1,b-a));}
int onsets(const std::vector<float>& v){ int c=0; bool hi=false; double peak=0; std::vector<double> r; for(size_t i=0;i+220<=v.size();i+=220) r.push_back(rms(v,i,i+220)); for(double x:r) peak=std::max(peak,x);
  for(double x:r){ if(!hi&&x>peak*0.5){c++;hi=true;} else if(hi&&x<peak*0.2) hi=false;} return c;}
void wait(int ms){ std::this_thread::sleep_for(std::chrono::milliseconds(ms)); }
float norm(const char* n, int choice, int count){ return count>1 ? choice/(float)(count-1) : 0; }
// zero crossings per second of the first 0.5 s: a rough brightness measure
double zc(const std::vector<float>& v){ int c=0; for(size_t i=1;i<v.size()&&i<22050;i++) if((v[i-1]<0)!=(v[i]<0)) c++; return c*2.0; }
std::vector<float> note(double secs){ midi(0x90,48,100); auto a=run(secs); midi(0x80,48,0); run(0.6); return a; }


AEffect* open1(void* h){ auto entry=(AEffect*(*)(audioMasterCallback))dlsym(h,"VSTPluginMain"); AEffect* x=entry(host);
  x->dispatcher(x,effOpen,0,0,0,0); x->dispatcher(x,effSetSampleRate,0,0,0,44100); x->dispatcher(x,effSetBlockSize,0,B,0,0);
  x->dispatcher(x,effMainsChanged,0,1,0,0); x->dispatcher(x,effStartProcess,0,0,0,0); return x; }
int count(const char* n){ int c=0; float last=-1; for(int k=0;k<=200;k++){ float v=k/200.0f; char b[256]={0}; e->setParameter(e,P(n),v); e->dispatcher(e,effGetParamDisplay,P(n),0,b,0); (void)b; } (void)last; return c; }
// choice index -> normalised for a choice parameter with n choices
float ch(int i,int n){ return n>1? i/(float)(n-1):0; }

static int fails=0;
#define CHECK(c, ...) do { bool ok_=(c); printf("%s  ", ok_?"PASS":"FAIL"); printf(__VA_ARGS__); printf("\n"); if(!ok_) fails++; } while(0)
std::string row(int r){ char n[32]; snprintf(n,sizeof n,"File Row %d",r); return disp(n); }
void tap(const char* n){ set(n,1.0f); wait(150); run(0.02); wait(100); }
void tapRow(int r){ char n[32]; snprintf(n,sizeof n,"File Row %d",r); tap(n); }
int panels=14;
int main(int argc,char**argv){
  void* h=dlopen(argv[1],RTLD_NOW); if(!h){printf("%s\n",dlerror());return 1;}
  e=open1(h);
  for(int i=0;i<e->numParams;i++){ char b[256]={0}; e->dispatcher(e,effGetParamName,i,0,b,0); idx[b]=i; }
  printf("params %d\n",e->numParams);
  wait(300);
  CHECK(disp("Osc1 Table Name")=="Basic Shapes", "OSC 1 table name at start (Init: Basic Shapes): %s", disp("Osc1 Table Name").c_str());
  set("Osc2 Table",ch(1,74)); wait(200); run(0.02); wait(100);
  CHECK(disp("Osc2 Table Name")=="Basic Shapes", "OSC 2 table name follows the picker: %s", disp("Osc2 Table Name").c_str());
  // open OSC 1's browser
  set("Panel",ch(11,panels)); wait(250); run(0.02); wait(100);
  printf("  path '%s' info '%s'\n",disp("File Path").c_str(),disp("File Info").c_str());
  CHECK(row(1)=="Samples  /" && row(2)=="Tables  /" && row(3)=="", "root rows: '%s' '%s' '%s' (no .hidden, no notes.txt)", row(1).c_str(),row(2).c_str(),row(3).c_str());
  tapRow(1);
  printf("  path '%s' info '%s'\n",disp("File Path").c_str(),disp("File Info").c_str());
  CHECK(row(1)=="Drums  /" && row(2)=="Many  /" && row(3)=="broken" && row(4)=="Vox Ah", "Samples rows: '%s' '%s' '%s' '%s'", row(1).c_str(),row(2).c_str(),row(3).c_str(),row(4).c_str());
  tapRow(3);   // broken.wav
  CHECK(disp("File Info").find("Can't read")!=std::string::npos && disp("Osc1 Table Name")=="Basic Shapes", "broken WAV: '%s', OSC 1 stays %s", disp("File Info").c_str(), disp("Osc1 Table Name").c_str());
  printf("  rows now: '%s' '%s' path '%s'\n", row(1).c_str(), row(2).c_str(), disp("File Path").c_str());
  midi(0x90,48,100); auto before=run(0.4); midi(0x80,48,0); run(1.0);
  tapRow(4);   // Vox Ah.wav
  wait(300); run(0.05); wait(200);
  CHECK(disp("Osc1 Table Name")=="Vox Ah", "OSC 1 now plays: %s (info '%s')", disp("Osc1 Table Name").c_str(), disp("File Info").c_str());
  CHECK(disp("Panel")=="Osc1 Files", "the browser stays open: %s", disp("Panel").c_str());
  midi(0x90,48,100); auto after=run(0.4); midi(0x80,48,0); run(1.0);
  CHECK(rms(after,0,after.size())>0.001 && std::fabs(rms(after,0,after.size())-rms(before,0,before.size()))>1e-4, "sound changed: rms %.4f -> %.4f", rms(before,0,before.size()), rms(after,0,after.size()));
  tapRow(2); // Many
  printf("  after tapping Many: path '%s' info '%s' row1 '%s'\n", disp("File Path").c_str(), disp("File Info").c_str(), row(1).c_str());
  CHECK(row(1)=="Tone 00" && row(8)=="Tone 07", "Many page 1: %s .. %s, info '%s'", row(1).c_str(), row(8).c_str(), disp("File Info").c_str());
  tap("File Page Down");
  CHECK(row(1)=="Tone 04" && row(8)=="Tone 11", "page down (clamped to the end): %s .. %s, info '%s'", row(1).c_str(), row(8).c_str(), disp("File Info").c_str());
  tap("File Page Up");
  CHECK(row(1)=="Tone 00", "page up: %s", row(1).c_str());
  tap("File Up"); tap("File Up");
  CHECK(row(1)=="Samples  /", "two BACKs: root again (%s)", row(1).c_str());
  tap("File Up");
  CHECK(row(1)=="Samples  /", "BACK at the top stays: %s, path '%s'", row(1).c_str(), disp("File Path").c_str());
  // OSC 3's browser loads into OSC 3
  set("Panel",ch(13,panels)); wait(250); run(0.02); wait(100);
  CHECK(row(1)=="Samples  /", "OSC 3 browser opens where we were: %s", row(1).c_str());
  tapRow(2); tapRow(1); wait(300); run(0.05); wait(200);
  CHECK(disp("Osc3 Table Name")=="Saw Morph" && disp("Osc1 Table Name")=="Vox Ah", "OSC 3: %s, OSC 1 still %s", disp("Osc3 Table Name").c_str(), disp("Osc1 Table Name").c_str());
  // WAV picture flags and WAV Bars (OSC 3 = Saw Morph: frame 1 a rising saw, the last a sine)
  CHECK(disp("Osc3 WAV")=="Yes" && disp("Osc2 WAV")=="No", "WAV flags: OSC 3 %s, OSC 2 %s", disp("Osc3 WAV").c_str(), disp("Osc2 WAV").c_str());
  set("WAV Bars",1.0f); set("Osc3 WT Pos",0.0f); wait(400); run(0.05); wait(300);
  float b1=e->getParameter(e,P("Osc3 Bar 1")), b32=e->getParameter(e,P("Osc3 Bar 32"));
  CHECK(b1<0.1f && b32>0.9f, "bars at WT POS 0 (saw): bar 1 %.2f, bar 32 %.2f", b1, b32);
  set("Osc3 WT Pos",1.0f); wait(400); run(0.05); wait(300);
  float b8=e->getParameter(e,P("Osc3 Bar 8")), b24=e->getParameter(e,P("Osc3 Bar 24"));
  CHECK(b8>0.9f && b24<0.1f, "bars at WT POS max (sine): bar 8 %.2f, bar 24 %.2f", b8, b24);
  set("WAV Bars",0.0f); wait(300); run(0.02); wait(200);
  CHECK(std::fabs(e->getParameter(e,P("Osc3 Bar 8"))-0.5f)<0.02f, "WAV Bars Off: bars flat (%.2f)", e->getParameter(e,P("Osc3 Bar 8")));
  // GENRE menu from the browser: back to the browser after a pick or CLOSE; from a page: back to the page
  set("Panel",0); wait(100); set("Browser",1); wait(150);
  set("Panel",ch(10,panels)); wait(150);
  CHECK(disp("Browser")=="Closed", "GENRE opened from the browser: browser %s under it", disp("Browser").c_str());
  set("Genre",ch(5,13)); wait(300); run(0.02); wait(200);
  CHECK(disp("Panel")=="Closed" && disp("Browser")=="Open", "after a genre pick: panel %s, browser %s", disp("Panel").c_str(), disp("Browser").c_str());
  set("Panel",ch(10,panels)); wait(150); set("Panel",0); wait(200);
  CHECK(disp("Browser")=="Open", "after CLOSE: browser %s", disp("Browser").c_str());
  set("Browser",0); wait(100); set("Panel",ch(10,panels)); wait(150); set("Genre",0); wait(300); run(0.02); wait(200);
  CHECK(disp("Panel")=="Closed" && disp("Browser")=="Closed", "GENRE from a page: panel %s, browser %s", disp("Panel").c_str(), disp("Browser").c_str());
  // save, then load into a fresh instance: the WAVs come back by path
  void* chunk=nullptr; VstIntPtr len=e->dispatcher(e,effGetChunk,0,0,&chunk,0);
  std::vector<char> saved((char*)chunk,(char*)chunk+len);
  AEffect* first=e;
  e=open1(h); wait(300);
  // make this instance's list differ: pick Tone 05 first, so Vox Ah would get another index
  set("Panel",ch(11,panels)); wait(250); run(0.02); tapRow(1); tapRow(2); tapRow(6); wait(300); run(0.05); wait(100);
  printf("  second instance first picks: %s\n", disp("Osc1 Table Name").c_str());
  e->dispatcher(e,effSetChunk,0,(VstIntPtr)saved.size(),saved.data(),0); wait(600); run(0.05); wait(300);
  CHECK(disp("Osc1 Table Name")=="Vox Ah" && disp("Osc3 Table Name")=="Saw Morph" && disp("Osc2 Table Name")=="Basic Shapes",
        "restored by path: %s / %s / %s", disp("Osc1 Table Name").c_str(), disp("Osc2 Table Name").c_str(), disp("Osc3 Table Name").c_str());
  midi(0x90,48,100); auto re=run(0.4); midi(0x80,48,0); run(1.0);
  CHECK(rms(re,0,re.size())>0.001, "restored instance plays: rms %.4f", rms(re,0,re.size()));
  e->dispatcher(e,effClose,0,0,0,0); e=first; e->dispatcher(e,effClose,0,0,0,0);
  printf("%s (%d failures)\n", fails? "FAIL":"PASS", fails);
  return fails?1:0;
}
