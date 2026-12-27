/* Spike 291: count [2,1] threshold networks over m relevant + u inert inputs (hidden weights in [-W,W],
   hidden thresholds in [-nW, nW+1], output v in {-1,0,1}^2, t0 in [-2,3]) computing each f(x).
   usage: spike291_thresh m u W   -> lines "m u f count" */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned long long u64;
typedef struct { u64 w[2]; u64 c; } Tab;
static Tab *tabs; static int D=0, cap=0;
static int find_or_add(u64 w0, u64 w1, u64 add){
  /* simple open addressing hash */
  static int *ht=NULL; static int hsz=0;
  if(!ht){ hsz=1<<20; ht=malloc(sizeof(int)*hsz); memset(ht,-1,sizeof(int)*hsz); }
  u64 h=(w0*0x9E3779B97F4A7C15ULL)^(w1*0xC2B2AE3D27D4EB4FULL); int i=(int)(h&(hsz-1));
  while(ht[i]>=0){ Tab*t=&tabs[ht[i]]; if(t->w[0]==w0&&t->w[1]==w1){ t->c+=add; return ht[i]; } i=(i+1)&(hsz-1); }
  if(D==cap){ cap=cap?cap*2:4096; tabs=realloc(tabs,sizeof(Tab)*cap); }
  tabs[D].w[0]=w0; tabs[D].w[1]=w1; tabs[D].c=add; ht[i]=D; return D++;
}
int main(int argc,char**argv){
  int m=atoi(argv[1]), u=atoi(argv[2]), Wt=atoi(argv[3]), n=m+u, R=1<<n, B=2*Wt+1;
  int nparam=1; for(int i=0;i<n;i++) nparam*=B;
  for(int p=0;p<nparam;p++){
    int wt[8]; int q=p; for(int i=0;i<n;i++){ wt[i]=q%B-Wt; q/=B; }
    int sums[128]; for(int r=0;r<R;r++){ int s=0; for(int i=0;i<n;i++) if((r>>i)&1) s+=wt[i]; sums[r]=s; }
    for(int t=-n*Wt;t<=n*Wt+1;t++){
      u64 w0=0,w1=0; for(int r=0;r<R;r++) if(sums[r]>=t){ if(r<64) w0|=1ULL<<r; else w1|=1ULL<<(r-64); }
      find_or_add(w0,w1,1);
    }
  }
  /* output gates: g as 4-bit table over (h1,h2) index h1|h2<<1, multiplicity over (v1,v2,t0) */
  u64 gm[16]={0};
  for(int v1=-1;v1<=1;v1++) for(int v2=-1;v2<=1;v2++) for(int t0=-2;t0<=3;t0++){
    int g=0; for(int a=0;a<2;a++) for(int b=0;b<2;b++) if(v1*a+v2*b>=t0) g|=1<<(a|(b<<1));
    gm[g]++;
  }
  u64 full0 = (R>=64)? ~0ULL : ((1ULL<<R)-1), full1 = (R>64)? ((R>=128)?~0ULL:((1ULL<<(R-64))-1)) : 0;
  int M=1<<m; int NF=1<<M;
  /* extension of f to all rows */
  u64 *E0=malloc(8*NF),*E1=malloc(8*NF);
  for(int f=0;f<NF;f++){ u64 e0=0,e1=0; for(int r=0;r<R;r++) if((f>>(r&(M-1)))&1){ if(r<64) e0|=1ULL<<r; else e1|=1ULL<<(r-64);} E0[f]=e0; E1[f]=e1; }
  unsigned __int128 *N=calloc(NF,sizeof(unsigned __int128));
  for(int i=0;i<D;i++){ u64 a0=tabs[i].w[0],a1=tabs[i].w[1];
    for(int j=0;j<D;j++){ u64 b0=tabs[j].w[0],b1=tabs[j].w[1];
      u64 cc=tabs[i].c*tabs[j].c;
      u64 p00_0=~a0&~b0&full0, p10_0=a0&~b0, p01_0=~a0&b0, p11_0=a0&b0;
      u64 p00_1=~a1&~b1&full1, p10_1=a1&~b1, p01_1=~a1&b1, p11_1=a1&b1;
      for(int g=0;g<16;g++){ if(!gm[g]) continue;
        u64 o0=((g&1)?p00_0:0)|((g&2)?p10_0:0)|((g&4)?p01_0:0)|((g&8)?p11_0:0);
        u64 o1=((g&1)?p00_1:0)|((g&2)?p10_1:0)|((g&4)?p01_1:0)|((g&8)?p11_1:0);
        int f=0; for(int r=0;r<M;r++) if((o0>>r)&1) f|=1<<r;
        if(o0==E0[f] && o1==E1[f]) N[f]+=(unsigned __int128)cc*gm[g];
      }
    }
  }
  for(int f=0;f<NF;f++) if(N[f]){ unsigned __int128 x=N[f]; char buf[64]; int k=63; buf[k]=0; do{ buf[--k]='0'+(int)(x%10); x/=10;}while(x); printf("%d %d %d %s\n",m,u,f,buf+k); }
  fprintf(stderr,"m=%d u=%d distinct hidden tables %d\n",m,u,D);
  return 0;
}
