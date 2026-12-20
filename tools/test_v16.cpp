// Warpline 1.6 test: MPE (per-note pitch bend, pressure, slide; master channel; MPE off as before; Param Lock on
// state load). Prints what it checks, exits 1 on a failure.
//   g++ -std=c++17 -O1 -g -fsanitize=address -I<sdk>/framework tools/test_v16.cpp -o test_v16 -ldl
//   ASAN_OPTIONS=detect_leaks=0 ./test_v16 build/native/warpline.so
#include "mpc_vst2_abi.h"
#include <dlfcn.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <string>
#include <vector>
#include <map>
#include <thread>
#include <chrono>
static VstTimeInfo ti{};
static VstIntPtr host(AEffect*, VstInt32 op, VstInt32, VstIntPtr, void*, float){
  if(op==audioMasterGetTime){ ti.sampleRate=44100; ti.tempo=120; ti.flags=kVstTempoValid; return (VstIntPtr)&ti;}
  if(op==1) return 2400; return 0;}
static AEffect* e; static std::map<std::string,int> idx; static const int B=128; static float L[B],R[B]; static float* outs[2]={L,R};
static std::vector<VstMidiEvent> pend; static int fails=0;
#define CHECK(c,...) do{ bool ok_=(c); printf("%s ",ok_?"ok  ":"FAIL"); printf(__VA_ARGS__); printf("\n"); if(!ok_) fails++; }while(0)
static int P(const char* n){ auto it=idx.find(n); if(it==idx.end()){printf("NO PARAM %s\n",n); exit(1);} return it->second;}
static void set(const char* n,float v){ e->setParameter(e,P(n),v);}
static float get(const char* n){ return e->getParameter(e,P(n));}
static std::string disp(const char* n){ char b[256]={0}; e->dispatcher(e,effGetParamDisplay,P(n),0,b,0); return b;}
static void midi(int s,int d1,int d2){ VstMidiEvent m{}; m.type=kVstMidiType; m.byteSize=sizeof m; m.midiData[0]=(char)s;m.midiData[1]=(char)d1;m.midiData[2]=(char)d2; pend.push_back(m);}
static void bend(int ch,int value){ midi(0xE0|ch, value&127, (value>>7)&127); }   // 0..16383
static std::vector<float> run(double secs){ std::vector<float> o; int n=(int)(secs*44100/B);
  for(int i=0;i<n;i++){ if(!pend.empty()){ std::vector<char> buf(sizeof(VstEvents)+pend.size()*sizeof(void*)); VstEvents* ev=(VstEvents*)buf.data(); ev->numEvents=(VstInt32)pend.size(); for(size_t k=0;k<pend.size();k++) ev->events[k]=(VstEvent*)&pend[k]; e->dispatcher(e,effProcessEvents,0,0,ev,0); }
    e->processReplacing(e,nullptr,outs,B); pend.clear();
    for(int k=0;k<B;k++){ if(!std::isfinite(L[k])){printf("NAN!\n");exit(1);} o.push_back(L[k]);} }
  return o;}
// The pitch of a held note: the lag of the strongest autocorrelation peak (50..1000 Hz) over the last 0.2 s.
static double hz(const std::vector<float>& v){
  size_t n=8820, a=v.size()-n; std::vector<double> r(900,0.0); double best=-1;
  for(int l=44; l<=882; l++){ double s=0; for(size_t i=a;i+l<v.size();i++) s+=v[i]*v[i+l]; r[l]=s/(double)(v.size()-a-l); best=std::max(best,r[l]); }
  // the first peak within 90% of the best (avoids octave errors), refined with a parabola
  int l=44; while(l<882 && r[l]<=best*0.9) l++;
  while(l<882 && r[l+1]>r[l]) l++;
  double d=0, den=r[l-1]-2*r[l]+r[l+1]; if(l>44 && l<882 && den!=0) d=0.5*(r[l-1]-r[l+1])/den;
  return 44100.0/(l+d); }
static double rms(const std::vector<float>& v){ double s=0; for(float x:v) s+=x*x; return std::sqrt(s/std::max<size_t>(1,v.size())); }
static void wait(int ms){ std::this_thread::sleep_for(std::chrono::milliseconds(ms)); }
static std::vector<char> chunk(){ void* p=nullptr; VstIntPtr n=e->dispatcher(e,effGetChunk,0,0,&p,0); return std::vector<char>((char*)p,(char*)p+n); }
static void load(std::vector<char>& c){ e->dispatcher(e,effSetChunk,0,(VstIntPtr)c.size(),c.data(),0); wait(400); run(0.05); wait(200); }
// one note on a channel, the pitch after 0.5 s (bend sent before the note: MPE controllers do that)
static double notePitch(int ch,int note,int b){ bend(ch,b); midi(0x90|ch,note,100); auto a=run(0.6); midi(0x80|ch,note,0); run(0.6); bend(ch,8192); run(0.02); return hz(a); }

int main(int argc,char**argv){
  if(argc<2){printf("usage: test_v16 warpline.so\n");return 1;}
  void* h=dlopen(argv[1],RTLD_NOW); if(!h){printf("%s\n",dlerror());return 1;}
  auto entry=(AEffect*(*)(audioMasterCallback))dlsym(h,"VSTPluginMain"); e=entry(host);
  e->dispatcher(e,effOpen,0,0,0,0); e->dispatcher(e,effSetSampleRate,0,0,0,44100); e->dispatcher(e,effSetBlockSize,0,B,0,0);
  e->dispatcher(e,effMainsChanged,0,1,0,0); e->dispatcher(e,effStartProcess,0,0,0,0);
  for(int i=0;i<e->numParams;i++){ char b[256]={0}; e->dispatcher(e,effGetParamName,i,0,b,0); idx[b]=i; }
  printf("params %d\n",e->numParams); wait(400); run(0.1);
  CHECK(std::string(P("MPE Slide On")==e->numParams-1?"last":"no")=="last", "MPE params are the last ones (MPE Slide On = %d of %d)", P("MPE Slide On"), e->numParams);
  CHECK(e->dispatcher(e,effCanDo,0,0,(void*)"mpcMPESettings",0)==1, "effCanDo mpcMPESettings");
  double base=notePitch(1,57,8192);
  printf("  A3 on channel 2: %.1f Hz\n",base);
  // MPE off: a channel 2 bend uses the patch's own (zone) bend range, not 12 semitones of 48
  double off=notePitch(1,57,8192+2048);
  CHECK(off/base<1.5, "MPE off: bend on channel 2 is the patch's range as before (%.1f Hz, x%.2f)", off, off/base);
  set("MPE On",1.0f); run(0.05);
  CHECK(disp("MPE On")=="On" && disp("MPE Bend Range")=="48", "MPE On, bend range %s", disp("MPE Bend Range").c_str());
  double up=notePitch(1,57,8192+2048);   // +12 of 48 semitones
  CHECK(std::fabs(up/base-2.0)<0.06, "MPE: channel 2 bend +12 st = octave up (%.1f Hz, x%.3f)", up, up/base);
  set("MPE Bend Range",24/96.0f); run(0.05);
  double up24=notePitch(1,57,8192+4096);  // half of 24 = +12
  CHECK(std::fabs(up24/base-2.0)<0.06, "MPE bend range 24: half up = octave (%.1f Hz, x%.3f)", up24, up24/base);
  set("MPE Bend Range",0.5f); run(0.05);
  // two notes, only one bent: the other stays put
  midi(0x91,57,100); midi(0x92,57,100); run(0.3); bend(2,8192+2048); run(0.1);
  midi(0x82,57,0); auto still=run(0.05); (void)still;
  auto one=run(0.5); double p1=hz(one);
  midi(0x81,57,0); run(0.6); bend(2,8192);
  CHECK(std::fabs(p1/base-1.0)<0.03, "note on channel 2 stays at its pitch while channel 3 bends (%.1f Hz)", p1);
  // master channel bend moves everything (zone bend, the patch's range)
  bend(0,16383); midi(0x91,57,100); auto m=run(0.6); midi(0x81,57,0); run(0.6); bend(0,8192);
  CHECK(hz(m)>base*1.05, "master channel bend raises a channel 2 note (%.1f Hz)", hz(m));
  // pressure and slide: no crash, sound stays finite; MPE Press Off ignores it
  midi(0x91,57,100); run(0.2); midi(0xD1,127,0); midi(0xB1,74,127); auto ps=run(0.4); midi(0x81,57,0); run(0.6); midi(0xD1,0,0); midi(0xB1,74,0); run(0.05);
  CHECK(rms(ps)>0.001, "pressure + slide on channel 2: plays (rms %.4f)", rms(ps));
  // the MACROS box readout shows the note channel, pressure and slide while MPE is on
  midi(0xB2,74,64); midi(0xD2,80,0); midi(0x92,60,100); run(0.2); wait(300); run(0.05);
  CHECK(disp("Pressure In")=="CH3 P63 S50", "MPE readout: %s", disp("Pressure In").c_str());
  midi(0x82,60,0); run(0.5);
  // Param Lock: a state with MPE off loads without switching MPE off while the lock is on
  set("MPE On",0.0f); run(0.05); auto off_state=chunk();
  set("MPE On",1.0f); set("MPE Parameter Lock",1.0f); run(0.05);
  load(off_state);
  CHECK(disp("MPE On")=="On" && disp("MPE Parameter Lock")=="On", "Param Lock on: loading a state keeps MPE %s (lock %s)", disp("MPE On").c_str(), disp("MPE Parameter Lock").c_str());
  set("MPE Parameter Lock",0.0f); run(0.05); auto unlocked=chunk(); (void)unlocked;
  load(off_state);
  CHECK(disp("MPE On")=="Off", "Param Lock off: the state's MPE setting comes back (%s)", disp("MPE On").c_str());
  CHECK(get("MPE Press On")>0.5f && get("MPE Slide On")>0.5f, "Press On / Slide On default On");
  // 1.6 MPC preset files: test_v16 <so> <chunk file> <expected patch>: the chunk inside an .xpl (after the 160-byte
  // FBCh header) loads that patch and leaves MPE alone
  if(argc>3){
    FILE* f=fopen(argv[2],"rb"); std::vector<char> c; if(f){ char b[4096]; size_t r; while((r=fread(b,1,sizeof b,f))>0) c.insert(c.end(),b,b+r); fclose(f);} 
    set("MPE On",1.0f); run(0.05);
    load(c); wait(1500); run(0.1); wait(300);
    CHECK(disp("Patch")==argv[3], "preset file loads %s (Patch shows %s)", argv[3], disp("Patch").c_str());
    CHECK(disp("MPE On")=="On", "preset file leaves MPE On");
  }
  e->dispatcher(e,effStopProcess,0,0,0,0); e->dispatcher(e,effClose,0,0,0,0);
  printf("%s (%d failures)\n", fails?"FAILED":"ALL OK", fails); return fails?1:0; }
