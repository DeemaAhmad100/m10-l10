import { useState } from "react";
import { RAGResponse } from "../lib/types";


const API_URL =
process.env.NEXT_PUBLIC_API_URL ||
"http://localhost:8000";



export default function RagPage(){

const [question,setQuestion]=useState("");
const [result,setResult]=useState<RAGResponse|null>(null);
const [error,setError]=useState("");



async function submit(){

setError("");

try{


const res=await fetch(
`${API_URL}/rag/answer`,
{
method:"POST",
headers:{
"Content-Type":"application/json"
},
body:JSON.stringify({
question,
k:4
})
}
);


const data=await res.json();


if(res.status===422){

setError(
JSON.stringify(data.detail)
);

return;

}


if(res.status===503){

setError(
"The backend is starting up — please try again in a moment."
);

return;

}


setResult(data);


}

catch{

setError(
"Could not reach the backend."
);

}

}



return (

<main>

<h1>
RAG — Cited Answer
</h1>


<input
value={question}
onChange={
e=>setQuestion(e.target.value)
}
/>


<button
onClick={submit}
disabled={!question}
>
Ask
</button>


<p>{error}</p>


{
result &&

<div>

<p>
{result.answer}
</p>


{
result.citations.map(
(c,i)=>(

<span
key={i}
data-testid="citation-marker"
>
[{i+1}]
</span>

))
}


</div>

}


</main>

);

}