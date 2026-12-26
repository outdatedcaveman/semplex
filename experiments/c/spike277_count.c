/* Spike 277: count all rank-7 decompositions of <2,2,2> over F_p (p = 2 or 3).
   A decomposition <-> a 7-set of projective rank-one bilinear forms u(x)v in F_p^16
   (u, v in F_p^4 projective), linearly independent, whose span contains the slice
   space W of T = sum E_ij (x) E_jk (x) E_ki. Canonical: greedy first independent
   triple modulo W. Prints JSON. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int p;
static int np_; static int pv[64][4];
static int F; static int form[1700][16];
static int W[4][16]; static int piv[4];
static int qimg[1700][12]; static int qcode[1700];
static int *bucket_start, *bucket_items; static int NQ;
static int md(int a){ a%=p; return a<0?a+p:a; }
static int inv(int a){ for(int x=1;x<p;x++) if(md(a*x)==1) return x; return 0; }
static void reduceW(const int *v, int *out16){ /* reduce v by RREF rows of W */
  int t[16]; memcpy(t,v,sizeof t);
  for(int r=0;r<4;r++){ int c=piv[r]; int f=t[c]; if(f){ for(int j=0;j<16;j++) t[j]=md(t[j]-f*W[r][j]); } }
  memcpy(out16,t,sizeof t);
}
static int nonpiv[12];
static int rank_of(int vecs[][16], int n){
  int a[8][16]; memcpy(a,vecs,sizeof(int)*16*n); int rk=0;
  for(int c=0;c<16 && rk<n;c++){
    int pr=-1; for(int r=rk;r<n;r++) if(a[r][c]){pr=r;break;}
    if(pr<0) continue;
    int tmp[16]; memcpy(tmp,a[pr],sizeof tmp); memcpy(a[pr],a[rk],sizeof tmp); memcpy(a[rk],tmp,sizeof tmp);
    int iv=inv(a[rk][c]); for(int j=0;j<16;j++) a[rk][j]=md(a[rk][j]*iv);
    for(int r=0;r<n;r++) if(r!=rk && a[r][c]){ int f=a[r][c]; for(int j=0;j<16;j++) a[r][j]=md(a[r][j]-f*a[rk][j]); }
    rk++;
  }
  return rk;
}
/* rank of vectors in Q (12-dim) */
static int rankQ(int (*v)[12], int n){
  int a[3][12]; memcpy(a,v,sizeof(int)*12*n); int rk=0;
  for(int c=0;c<12 && rk<n;c++){
    int pr=-1; for(int r=rk;r<n;r++) if(a[r][c]){pr=r;break;}
    if(pr<0) continue;
    int tmp[12]; memcpy(tmp,a[pr],sizeof tmp); memcpy(a[pr],a[rk],sizeof tmp); memcpy(a[rk],tmp,sizeof tmp);
    int iv=inv(a[rk][c]); for(int j=0;j<12;j++) a[rk][j]=md(a[rk][j]*iv);
    for(int r=0;r<n;r++) if(r!=rk && a[r][c]){ int f=a[r][c]; for(int j=0;j<12;j++) a[r][j]=md(a[r][j]-f*a[rk][j]); }
    rk++;
  }
  return rk;
}
static int code12(const int *v){ int c=0; for(int j=11;j>=0;j--) c=c*p+v[j]; return c; }
int main(int argc,char**argv){
  p=atoi(argv[1]);
  /* projective points of F_p^4 */
  np_=0;
  for(int a=0;a<p;a++)for(int b=0;b<p;b++)for(int c=0;c<p;c++)for(int d=0;d<p;d++){
    int v[4]={a,b,c,d}; int k=0; while(k<4 && v[k]==0) k++; if(k==4||v[k]!=1) continue;
    memcpy(pv[np_++],v,sizeof v);
  }
  F=0; for(int i=0;i<np_;i++) for(int j=0;j<np_;j++){ for(int a=0;a<4;a++) for(int b=0;b<4;b++) form[F][a*4+b]=md(pv[i][a]*pv[j][b]); F++; }
  /* slices: for z = E_ki: sum_j E_ij (x) E_jk ; index of E_ab = a*2+b */
  int r=0;
  for(int k=0;k<2;k++) for(int i=0;i<2;i++){ memset(W[r],0,sizeof W[r]);
    for(int j=0;j<2;j++){ int x=i*2+j, y=j*2+k; W[r][x*4+y]=md(W[r][x*4+y]+1);} r++; }
  /* RREF of W */
  int rk=0;
  for(int c=0;c<16 && rk<4;c++){
    int pr=-1; for(int rr=rk;rr<4;rr++) if(W[rr][c]){pr=rr;break;}
    if(pr<0) continue;
    int tmp[16]; memcpy(tmp,W[pr],sizeof tmp); memcpy(W[pr],W[rk],sizeof tmp); memcpy(W[rk],tmp,sizeof tmp);
    int iv=inv(W[rk][c]); for(int j=0;j<16;j++) W[rk][j]=md(W[rk][j]*iv);
    for(int rr=0;rr<4;rr++) if(rr!=rk && W[rr][c]){ int f=W[rr][c]; for(int j=0;j<16;j++) W[rr][j]=md(W[rr][j]-f*W[rk][j]); }
    piv[rk]=c; rk++;
  }
  if(rk!=4){ fprintf(stderr,"W rank %d\n",rk); return 1; }
  int nn=0; for(int c=0;c<16;c++){ int isp=0; for(int q=0;q<4;q++) if(piv[q]==c) isp=1; if(!isp) nonpiv[nn++]=c; }
  NQ=1; for(int j=0;j<12;j++) NQ*=p;
  int *cnt=calloc(NQ+1,sizeof(int));
  for(int f=0;f<F;f++){ int t[16]; reduceW(form[f],t); int zero=1; for(int j=0;j<12;j++){ qimg[f][j]=t[nonpiv[j]]; if(qimg[f][j]) zero=0; }
    if(zero){ fprintf(stderr,"form in W\n"); return 1; } qcode[f]=code12(qimg[f]); cnt[qcode[f]]++; }
  bucket_start=calloc(NQ+1,sizeof(int)); for(int c=0;c<NQ;c++) bucket_start[c+1]=bucket_start[c]+cnt[c];
  bucket_items=malloc(sizeof(int)*F); int *fill=calloc(NQ,sizeof(int));
  for(int f=0;f<F;f++){ int c=qcode[f]; bucket_items[bucket_start[c]+fill[c]++]=f; }
  long long total=0, triples=0;
  int cand[4096];
  for(int f1=0;f1<F;f1++) for(int f2=f1+1;f2<F;f2++){
    int v2[2][12]; memcpy(v2[0],qimg[f1],sizeof v2[0]); memcpy(v2[1],qimg[f2],sizeof v2[1]);
    if(rankQ(v2,2)<2) continue;
    /* RREF basis of span(img f1, img f2) for fast independence tests */
    int B2[2][12]; int bp[2]; memcpy(B2,v2,sizeof B2);
    { int rr=0; for(int c=0;c<12&&rr<2;c++){ int pr=-1; for(int k=rr;k<2;k++) if(B2[k][c]){pr=k;break;}
        if(pr<0) continue; int tmp[12]; memcpy(tmp,B2[pr],sizeof tmp); memcpy(B2[pr],B2[rr],sizeof tmp); memcpy(B2[rr],tmp,sizeof tmp);
        int iv=inv(B2[rr][c]); for(int j=0;j<12;j++) B2[rr][j]=md(B2[rr][j]*iv);
        for(int k=0;k<2;k++) if(k!=rr&&B2[k][c]){int f=B2[k][c]; for(int j=0;j<12;j++) B2[k][j]=md(B2[k][j]-f*B2[rr][j]);}
        bp[rr]=c; rr++; } }
    for(int f3=f2+1;f3<F;f3++){
      { int t[12]; memcpy(t,qimg[f3],sizeof t);
        for(int k=0;k<2;k++){ int f=t[bp[k]]; if(f) for(int j=0;j<12;j++) t[j]=md(t[j]-f*B2[k][j]); }
        int z=1; for(int j=0;j<12;j++) if(t[j]){z=0;break;} if(z) continue; }
      triples++;
      int nc=0;
      for(int c1=0;c1<p;c1++)for(int c2=0;c2<p;c2++)for(int c3=0;c3<p;c3++){
        if(!c1&&!c2&&!c3) continue;
        int v[12]; for(int j=0;j<12;j++) v[j]=md(c1*qimg[f1][j]+c2*qimg[f2][j]+c3*qimg[f3][j]);
        int code=code12(v);
        for(int b=bucket_start[code];b<bucket_start[code+1];b++){
          int g=bucket_items[b];
          if(g<=f1||g==f2||g==f3) continue;
          if(g<f2 && (c2||c3)) continue;      /* must lie in span(img f1) */
          if(g>f2 && g<f3 && c3) continue;     /* must lie in span(img f1, img f2) */
          cand[nc++]=g;
        }
      }
      if(nc<4) continue;
      for(int a=0;a<nc;a++)for(int b=a+1;b<nc;b++)for(int c=b+1;c<nc;c++)for(int d=c+1;d<nc;d++){
        int vv[7][16]; int ids[7]={f1,f2,f3,cand[a],cand[b],cand[c],cand[d]};
        for(int t=0;t<7;t++) memcpy(vv[t],form[ids[t]],sizeof vv[t]);
        if(rank_of(vv,7)==7) total++;
      }
    }
  }
  printf("{\"p\": %d, \"forms\": %d, \"independent_triples\": %lld, \"decompositions\": %lld}\n",p,F,triples,total);
  return 0;
}
