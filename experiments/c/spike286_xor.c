/* Spike 286: exact counts of And/Xor formulas (plane binary trees, s leaves,
   gates AND/OR, leaves = literals of x1, x2 and canonical fresh variables with
   positive first occurrence) computing each f(x1,x2), by number of fresh vars.
   Output: lines "s f nf count". */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#define MAXS 9
#define NV (2+MAXS)          /* x1,x2 + up to MAXS fresh */
typedef unsigned long long u64;
static int S;
static char prog[2*MAXS];    /* postfix: 'L' leaf, '&', '|' */
static int plen;
static u64 count[16][MAXS+1];
/* full truth tables over NVF = 2+S vars */
static int NVF, NW;          /* words */
static u64 lit_full[2*NV][ (1<<(2+MAXS))/64 ];
static u64 lit_q[2*NV];      /* quick 64-row subset */
static int qrow[64];
static int labels[MAXS];     /* literal index: 2*var + neg */
static long long nevals=0;

static void evalq(u64 *out){
  u64 st[MAXS]; int sp=0, li=0;
  for(int i=0;i<plen;i++){
    char c=prog[i];
    if(c=='L') st[sp++]=lit_q[labels[li++]];
    else { u64 b=st[--sp], a=st[--sp]; st[sp++]= (c=='&')? (a&b):(a^b); }
  }
  *out=st[0];
}
static int fullf(void){ /* returns f index if formula independent of fresh vars, else -1 */
  static u64 st[MAXS][(1<<(2+MAXS))/64];
  int sp=0, li=0;
  for(int i=0;i<plen;i++){
    char c=prog[i];
    if(c=='L'){ memcpy(st[sp],lit_full[labels[li++]],NW*8); sp++; }
    else { sp--; u64 *b=st[sp], *a=st[sp-1];
      if(c=='&') for(int w=0;w<NW;w++) a[w]&=b[w]; else for(int w=0;w<NW;w++) a[w]^=b[w]; }
  }
  /* row index = x1 | x2<<1 | fresh<<2 ; check value depends only on low 2 bits */
  int f=0;
  for(int xs=0;xs<4;xs++){
    int v0 = (st[0][xs/64]>>(xs%64))&1ULL;
    for(int r=xs;r<(1<<NVF);r+=4){ int v=(st[0][r/64]>>(r%64))&1ULL; if(v!=v0) return -1; }
    if(v0) f|=1<<xs;
  }
  return f;
}
static void label(int pos,int nf){
  if(pos==S){
    nevals++;
    u64 q; evalq(&q);
    /* quick consistency: rows with same (x1,x2) must agree */
    for(int r=0;r<64;r++){ int xs=qrow[r]&3; (void)xs; }
    u64 m0=0,m1=0; /* group masks precomputed below via static */
    static u64 grp[4]; static int init=0;
    if(!init){ for(int r=0;r<64;r++) grp[qrow[r]&3]|=1ULL<<r; init=1; }
    for(int g=0;g<4;g++){ u64 v=q&grp[g]; if(v!=0 && v!=grp[g]) return; }
    (void)m0;(void)m1;
    int f=fullf(); if(f>=0) count[f][nf]++;
    return;
  }
  for(int l=0;l<4;l++){ labels[pos]=l; label(pos+1,nf); }        /* x1,~x1,x2,~x2 */
  for(int j=0;j<nf;j++) for(int ng=0;ng<2;ng++){ labels[pos]=2*(2+j)+ng; label(pos+1,nf); }
  labels[pos]=2*(2+nf); label(pos+1,nf+1);                       /* new fresh, positive */
}
/* enumerate plane binary trees with n leaves in postfix, with gate labels */
static void tree(int n, void (*k)(void));
static void (*cont)(void);
static int stackN[64], sN=0;
/* generate postfix of a tree with n leaves, then call continuation */
static void gen(int n, void (*after)(void));
static void (*after_stack[64])(void); static int as=0;
static void emit_done(void){ label(0,0); }
/* recursive generator using explicit continuation via callbacks is awkward in C;
   use a simple recursive function that appends to prog and recurses on a work list */
static int work[64], wl=0; /* pending items: >0 = subtree of n leaves, -1='&', -2='|' */
static void run(void){
  if(wl==0){ label(0,0); return; }
  int it=work[--wl];
  if(it==-1||it==-2){ prog[plen++]= it==-1?'&':'^'; run(); plen--; work[wl++]=it; return; }
  int n=it;
  if(n==1){ prog[plen++]='L'; run(); plen--; work[wl++]=it; return; }
  for(int a=1;a<n;a++) for(int g=-1;g>=-2;g--){
    /* postfix: left subtree, right subtree, gate. work is a stack: push in reverse */
    work[wl++]=g; work[wl++]=n-a; work[wl++]=a;
    run();
    wl-=3;
  }
  work[wl++]=it;
}
int main(int argc,char**argv){
  S=atoi(argv[1]); NVF=2+S; NW=((1<<NVF)+63)/64;
  srand(12345);
  for(int r=0;r<64;r++){ int xs=r&3; int fr=rand()&((1<<S)-1); qrow[r]=xs|(fr<<2); }
  for(int v=0;v<NVF;v++){
    for(int ng=0;ng<2;ng++){
      int li=2*v+ng; memset(lit_full[li],0,sizeof lit_full[li]);
      for(int r=0;r<(1<<NVF);r++){ int b=((r>>v)&1)^ng; if(b) lit_full[li][r/64]|=1ULL<<(r%64); }
      u64 q=0; for(int r=0;r<64;r++){ int b=((qrow[r]>>v)&1)^ng; if(b) q|=1ULL<<r; } lit_q[li]=q;
    }
  }
  plen=0; wl=0; work[wl++]=S; run();
  fprintf(stderr,"s=%d evals=%lld\n",S,nevals);
  for(int f=0;f<16;f++) for(int nf=0;nf<=S;nf++) if(count[f][nf]) printf("%d %d %d %llu\n",S,f,nf,count[f][nf]);
  return 0;
}
