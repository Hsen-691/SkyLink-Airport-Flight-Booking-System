async function refreshBoard(){
  const body=document.body;
  const board=body.dataset.board || 'departures';
  const table=document.querySelector('#boardTable tbody');
  if(!table) return;
  try{
    const res=await fetch(`/api/airport/flights?board=${board}`);
    const flights=await res.json();
    table.innerHTML=flights.map(f=>{
      const time=board==='departures'?f.departure_time:f.arrival_time;
      const place=board==='departures'?f.destination:f.origin;
      const blink=['Boarding','Delayed','Cancelled'].includes(f.status)?'blink':'';
      return `<tr><td>${time}</td><td>${f.flight_number}</td><td>${f.airline}</td><td>${place}</td><td>${f.gate}</td><td>${f.terminal}</td><td><span class="status ${blink}">${f.status}</span></td></tr>`;
    }).join('');
  }catch(e){console.error(e)}
}
setInterval(refreshBoard,5000);
