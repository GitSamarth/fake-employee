import Round from './Round.jsx'
import React, { useState } from 'react'
import { createRoot } from 'react-dom/client'
import { useRoom } from './useRoom'
import './index.css'

function Badge() {
  return <svg aria-hidden="true" className="mx-auto w-32" viewBox="0 0 160 122" stroke="currentColor" strokeWidth="4" strokeLinejoin="round">
    <path fill="#ffce45" d="M21 28l4 12 12 4-12 4-4 12-4-12-12-4 12-4zM137 70l4 10 10 4-10 4-4 10-4-10-10-4 10-4z"/>
    <g transform="rotate(-10 80 60)">
      <rect x="44" y="20" width="80" height="94" rx="11" fill="currentColor"/>
      <rect x="40" y="15" width="80" height="94" rx="11" fill="#b6a1ff"/>
      <rect x="70" y="4" width="20" height="24" rx="5" fill="#ffce45"/>
      <path d="M54 96q4-20 26-20t26 20Z" fill="white"/>
      <circle cx="80" cy="59" r="21" fill="#ffce45"/>
      <rect x="54" y="49" width="52" height="18" rx="9" fill="currentColor"/>
      <path d="M66 56l8 4m12 0 8-4" stroke="white" strokeLinecap="round"/>
    </g>
  </svg>
}

function Entry({ connect, status, error, leave }) {
  const [mode, setMode] = useState(0)
  const join = mode === 1
  function submit(event) {
    event.preventDefault()
    const fields = Object.fromEntries(new FormData(event.target))
    connect({ type: ['create', 'join', 'office'][mode], ...fields })
  }
  return <>
    <Badge/>
    <h1 className="mt-3 text-[clamp(2rem,10vw,3rem)] font-black tracking-tighter leading-none">Fake <span>Employee</span></h1>
    <p className="mt-3 mb-7">One office. One liar. Trust nobody.</p>
    <form className="paper text-left" onSubmit={submit}>
      <div className="flex rounded-xl bg-stone-100 p-1 mb-5">
        {['Create room','Join room','Tournament'].map((label,i) =>
          <button type="button" key={label} aria-pressed={mode === i}
            className="flex-1 rounded-lg py-2.5 text-xs sm:text-sm" onClick={() => setMode(i)}>{label}</button>)}
      </div>
      {mode === 2 && <p className="mb-4 text-sm">8–50 players · One office code. The top two from each qualifier advance to the final.</p>}
      <label>Nickname<input name="name" placeholder="Your office alias" maxLength="18" required autoComplete="off"/></label>
      {join && <label>Room code<input className="uppercase" name="code" placeholder="ABCDE" maxLength="5" required autoComplete="off"/></label>}
      {error && <p role="alert" className="mb-3 text-red-800">{error}</p>}
      <button className="primary" disabled={!!status}>{status || (['Create room →','Join room →','Create tournament →'][mode])}</button>
      {status && <button type="button" className="mt-4" onClick={leave}>Cancel</button>}
    </form>
    <button type="button" disabled={!!status} className="mt-6 w-full rounded-xl bg-amber-200 py-3 border-2"
      onClick={() => connect({ type: 'demo', name: 'You' })}>Try solo demo · 3 bots</button>
    <p className="mt-4 text-sm font-bold">4–10 players · 5 rounds · 8–10 min</p>
  </>
}

function Lobby({ room, id, status, leave, send }) {
  const [equal, setEqual] = useState(false)
  const table = room.table
  const capacity = table ? room.players.length : room.office ? 50 : 10
  const count = room.players.filter(p => p.online).length
  return <>
    <h1 className="text-2xl font-black tracking-tight">Fake <span>Employee</span></h1>
    <section className="paper mt-5">
      {table ? <>
        <h2 className="text-2xl font-black">{table.label}</h2>
        <p className="note">{table.final ? 'You qualified! Everyone starts at zero.' : 'Top two advance. Discuss only with this room.'}</p>
        {table.final && table.drawn && <p className="mb-3 text-sm">A random draw settled a qualifier cutoff tie.</p>}
        <p className="mb-4 text-sm">{capacity} rounds · One imposter turn each</p>
      </> : <>
      <h2 className="text-xs tracking-widest font-bold uppercase">{room.office ? 'Office code' : 'Room code'}</h2>
      <strong className="text-5xl tracking-widest block my-2">{room.code}</strong>
      <p className="text-sm mb-6">Share this code with your team.</p>
      {room.office && <p className="note">8–50 players · {Math.max(2, Math.ceil(count / 10))} qualifiers. Ties use correct votes, then correct guesses, then a random draw.</p>}
      </>}
      <h2 className="text-left font-bold">Players online · {count}/{capacity}</h2>
      <ul className="mt-2 mb-4">
        {room.players.map(p => <li key={p.id} className="flex items-center gap-2 border-t border-stone-200 py-3">
          <i className={'rounded-full size-2 shrink-0 ' + (p.online ? 'bg-green-600' : 'bg-gray-400')}/>
          <b className="break-all">{p.name}</b>{p.id === id && ' (you)'}
          {p.id === room.host && <small className="ml-auto rounded-full bg-amber-200 px-3 font-bold">Host</small>}
          {!p.online && <small className="ml-auto">Offline</small>}
        </li>)}
      </ul>
      <p role="status" className="rounded-xl bg-violet-100 p-3 font-bold">{status ||
        (room.ready ? 'Team ready' : 'Waiting for ' + ((table ? capacity : room.office ? 8 : 4)-count) + ' more')}</p>
      {room.ready && id === room.host && <>
        {!table && !room.office && <label className="flex gap-2 items-center justify-center mt-4 text-sm">
          <input type="checkbox" checked={equal} onChange={e => setEqual(e.target.checked)}/>
          One turn each ({count} rounds)
        </label>}
        <button disabled={!!status} onClick={() => send('start', { equal })} className="primary mt-4">{room.office ? 'Split into rooms' : table ? (table.final ? 'Start final' : 'Start qualifier') : 'Start game'}</button>
      </>}
      {room.ready && id !== room.host && <p className="mt-3">Waiting for the host to start.</p>}
    </section>
    {table ? <p className="mt-6 text-sm">Keep this tab open to keep your seat.</p> :
      <button onClick={leave} className="mt-6 underline underline-offset-4">Leave room</button>}
  </>
}

function App() {
  const game = useRoom()
  return <main className="mx-auto w-full max-w-md text-center px-5 py-8">
    {!game.room ? <Entry {...game}/> : game.room.game ? <Round {...game}/> : <Lobby {...game}/>}
  </main>
}
createRoot(document.getElementById('root')).render(<App/>)
