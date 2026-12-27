/* Spike 304: copy of spike288_xor3.c with M = 2 (And/Xor formula counts over x1, x2 + fresh variables). */
/* Spike 288: exact counts of And/Xor formulas over x1..x3 plus canonical fresh
   variables (first occurrence positive), s leaves, computing each f(x1,x2,x3).
   Usage: spike278_formulas s shard nshards  -> lines "s f nf count". */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define M 2
#define MAXS 8
#define NV (M+MAXS)
typedef unsigned long long u64;
static int S, SHARD, NSH; static long long shape_id=0;
static char prog[2*MAXS]; static int plen;
static u64 count[256][MAXS+1];
static int NVF, NW;
static u64 lit_full[2*NV][(1<<(M+MAXS))/64];
static u64 lit_q[2*NV]; static int qrow[64]; static u64 grp[1<<M];
static int labels[MAXS];
static void label(int pos,int nf);
static int fullf(void){
  static u64 st[MAXS][(1<<(M+MAXS))/64]; int sp=0, li=0;
  for(int i=0;i<plen;i++){ char c=prog[i];
    if(c=='L'){ memcpy(st[sp],lit_full[labels[li++]],NW*8); sp++; }
    else { sp--; u64 *b=st[sp], *a=st[sp-1];
      if(c=='&') for(int w=0;w<NW;w++) a[w]&=b[w]; else for(int w=0;w<NW;w++) a[w]^=b[w]; } }
  int f=0;
  for(int xs=0;xs<(1<<M);xs++){
    int v0=(st[0][xs/64]>>(xs%64))&1ULL;
    for(int r=xs;r<(1<<NVF);r+=(1<<M)){ int v=(st[0][r/64]>>(r%64))&1ULL; if(v!=v0) return -1; }
    if(v0) f|=1<<xs; }
  return f;
}
static void label(int pos,int nf){
  if(pos==S){
    u64 st[MAXS]; int sp=0, li=0;
    for(int i=0;i<plen;i++){ char c=prog[i];
      if(c=='L') st[sp++]=lit_q[labels[li++]];
      else { u64 b=st[--sp], a=st[--sp]; st[sp++]=(c=='&')?(a&b):(a^b); } }
    u64 q=st[0];
    for(int g=0;g<(1<<M);g++){ u64 v=q&grp[g]; if(v!=0 && v!=grp[g]) return; }
    int f=fullf(); if(f>=0) count[f][nf]++;
    return; }
  for(int l=0;l<2*M;l++){ labels[pos]=l; label(pos+1,nf); }
  for(int j=0;j<nf;j++) for(int ng=0;ng<2;ng++){ labels[pos]=2*(M+j)+ng; label(pos+1,nf); }
  labels[pos]=2*(M+nf); label(pos+1,nf+1);
}
static int work[64], wl=0;
static void run(void){
  if(wl==0){ if((shape_id++ % NSH)==SHARD) label(0,0); return; }
  int it=work[--wl];
  if(it<0){ prog[plen++]= it==-1?'&':'^'; run(); plen--; work[wl++]=it; return; }
  if(it==1){ prog[plen++]='L'; run(); plen--; work[wl++]=it; return; }
  for(int a=1;a<it;a++) for(int g=-1;g>=-2;g--){ work[wl++]=g; work[wl++]=it-a; work[wl++]=a; run(); wl-=3; }
  work[wl++]=it;
}
int main(int argc,char**argv){
  S=atoi(argv[1]); SHARD=argc>2?atoi(argv[2]):0; NSH=argc>3?atoi(argv[3]):1;
  NVF=M+S; NW=((1<<NVF)+63)/64;
  srand(12345);
  for(int r=0;r<64;r++){ int xs=r&((1<<M)-1); int fr=S?(rand()&((1<<S)-1)):0; qrow[r]=xs|(fr<<M); }
  for(int r=0;r<64;r++) grp[qrow[r]&((1<<M)-1)]|=1ULL<<r;
  for(int v=0;v<NVF;v++) for(int ng=0;ng<2;ng++){
    int li=2*v+ng; memset(lit_full[li],0,sizeof lit_full[li]);
    for(int r=0;r<(1<<NVF);r++){ int b=((r>>v)&1)^ng; if(b) lit_full[li][r/64]|=1ULL<<(r%64); }
    u64 q=0; for(int r=0;r<64;r++){ int b=((qrow[r]>>v)&1)^ng; if(b) q|=1ULL<<r; } lit_q[li]=q; }
  plen=0; wl=0; work[wl++]=S; run();
  for(int f=0;f<256;f++) for(int nf=0;nf<=S;nf++) if(count[f][nf]) printf("%d %d %d %llu\n",S,f,nf,count[f][nf]);
  return 0;
}
