import { useState } from "react";
import { KGResponse } from "../lib/types";


const API_URL =
process.env.NEXT_PUBLIC_API_URL ||
"http://localhost:8000";


export default function KgPage(){

const [question,setQuestion]=useState("");
const [result,setResult]=useState<KGResponse|null>(null);
const [error,setError]=useState("");



async function submit(){

setError("");

try{

const res=await fetch(
`${API_URL}/kg/query`,
{
method:"POST",
headers:{
"Content-Type":"application/json"
},
body:JSON.stringify({
question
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
Knowledge Graph — Recipe Query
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

<>

<pre>
{result.cypher}
</pre>


<table>

<tbody>

{
result.rows.map(
(row,i)=>(

<tr
key={i}
data-testid="kg-row"
>

<td>
{JSON.stringify(row)}
</td>

</tr>

))
}

</tbody>

</table>

</>

}


</main>

);

}