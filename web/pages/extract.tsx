import { useState } from "react";
import { ExtractResponse } from "../lib/types";


const API_URL =
  process.env.NEXT_PUBLIC_API_URL ||
  "http://localhost:8000";


export default function ExtractPage() {

  const [text,setText] = useState("");
  const [result,setResult] =
    useState<ExtractResponse | null>(null);

  const [error,setError] = useState("");



  async function submit(){

    setError("");

    try{

      const res = await fetch(
        `${API_URL}/extract`,
        {
          method:"POST",
          headers:{
            "Content-Type":"application/json"
          },
          body:JSON.stringify({
            text
          })
        }
      );


      const data = await res.json();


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
        Extract — Named Entity Recognition
      </h1>


      <textarea
        value={text}
        onChange={
          e=>setText(e.target.value)
        }
      />


      <button
        onClick={submit}
        disabled={!text}
      >
        Extract
      </button>


      <p>{error}</p>


      {
        result?.entities.map(
          (entity,index)=>(

          <span
            key={index}
            data-testid="entity-span"
          >
            {entity.text} ({entity.label})
          </span>

        ))
      }


    </main>

  );
}