// a sample pattern, it does not scan: put the rows of your own code here ('1' = dark)
const QR=Array.from({length:29},(_,j)=>Array.from({length:29},(_,i)=>{const f=(a,b)=>{const x=i-a,y=j-b;return x<0||y<0||x>6||y>6?null:(x%6===0||y%6===0||(x>1&&x<5&&y>1&&y<5)?'1':'0')};return f(0,0)??f(22,0)??f(0,22)??((i*7+j*13+i*j)%3?'0':'1')}).join(''));
