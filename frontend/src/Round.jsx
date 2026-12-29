import React, { useEffect, useState } from 'react'

const headings = {
  paused: 'Waiting for players', waiting: 'Welcome back',
  private: 'Keep this private', react: 'Your reaction', discuss: 'Talk it over',
  vote: 'Who’s bluffing?', guess: 'Last chance', reveal: 'The reveal',
  finished: 'Final standings',
}

function Clock({ endsAt }) {
  const [now, setNow] = useState(Date.now)
  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), 200)
    return () => clearInterval(timer)
  }, [])
  return <b className="rounded-full bg-amber-200 px-3 py-1 tabular-nums">
    {Math.max(0, Math.ceil((endsAt - now) / 1000))}s
  </b>
}

function Reaction({ game, send }) {
  const [emoji, setEmoji] = useState('')
  const [word, setWord] = useState('')
  const valid = /^\p{L}{1,20}$/u.test(word)
  if (game.locked) return <p className="note">Reaction locked. Waiting for the team.</p>
  function submit(event) {
    event.preventDefault()
    if (emoji && valid) send('react', { emoji, word })
  }
  return <form onSubmit={submit}>
    <div className="grid grid-cols-6 gap-1 my-4">
      {game.emojis.map(icon => <button type="button" key={icon} aria-pressed={emoji === icon}
        className="rounded-lg text-xl py-2 bg-stone-100" onClick={() => setEmoji(icon)}>{icon}</button>)}
    </div>
    <label>One word · up to 20 letters
      <input autoComplete="off" placeholder="Your clue" value={word}
        maxLength={20} onChange={event => setWord(event.target.value)}/>
    </label>
    {word && !valid && <p className="mb-3 text-red-800">Use letters only, without spaces.</p>}
    <button className="primary" disabled={!emoji || !valid}>Lock reaction</button>
  </form>
}

function Clues({ game, id, send }) {
  const voting = game.phase === 'vote'
  return <>
    <p className="note">{!voting ? (game.demo ? 'Compare the clues. Who might be bluffing?' : 'Question the clues out loud. Keep the situation secret.')
      : game.locked ? 'Your vote is private.' : 'Tap one teammate to lock your vote.'}</p>
    {Object.entries(game.names).map(([pid, name]) => {
      const clue = game.clues[pid]
      const canVote = voting && !game.locked && pid !== id
      return <button key={pid} disabled={!canVote} onClick={() => send('vote', { target: pid })}
        className={'choice ' + (game.myVote === pid ? 'picked' : canVote ? 'selectable' : '')}>
        <b>{name}{pid === id && ' (you)'}</b>
        {game.myVote === pid && <span className="block text-sm">✓ Your vote</span>}
        <span className="block font-normal">{clue ? clue.emoji + ' ' + clue.word : 'No reaction'}</span>
      </button>
    })}
  </>
}

function OfficeResult({ table, game, id }) {
  return <>
    {!table.final && <>
      <p className="note">{table.winners.includes(id) ? 'You qualified!' : 'Your qualifier is complete.'}</p>
      <p>Advancing · {table.winners.map(pid => game.roster[pid]).join(', ')}</p>
      {table.drawn && <p className="text-sm">A random draw settled the cutoff tie.</p>}
      <p className="mt-2 text-sm">{table.completed}/{table.count} qualifiers finished</p>
    </>}
    {table.champions && <p className="note">Office champions · {table.champions.join(', ')}</p>}
  </>
}

function Results({ game, host, send, ready, id, table }) {
  const ids = Object.keys(game.scores).sort((a,b) => game.scores[b] - game.scores[a])
  const winners = ids.filter(pid => game.scores[pid] === game.scores[ids[0]])
  const final = game.phase === 'finished'
  return <>
    {final && table ? <OfficeResult table={table} game={game} id={id}/> : final ? <p className="note">{winners.length > 1 ? 'Shared win' : 'Winner'} · {winners.map(pid => game.roster[pid]).join(', ')}</p> : <>
      <p className="note">{game.names[game.imposter]} {game.caught ? 'was caught!' : 'escaped!'}</p>
      <p className="my-3">{game.situation}</p>
      {game.caught && <p className="text-sm mb-3"><b>Imposter’s guess · </b>{game.guess || 'No guess'}</p>}
    </>}
    <table className="w-full text-left my-4 text-sm">
      <thead><tr><th>Player</th>{!final && <><th>Votes</th><th>Earned</th></>}<th>Total</th></tr></thead>
      <tbody>{ids.map(pid => <tr className={'border-t border-stone-200 ' + (pid === id ? 'bg-violet-50' : '')} key={pid}>
        <td className="py-2 break-all">{game.roster[pid]}</td>
        {!final && <><td>{game.totals[pid] || 0}</td><td>+{game.points[pid] || 0}</td></>}
        <td className="font-bold text-violet-800">{game.scores[pid]}</td>
      </tr>)}</tbody>
    </table>
    {!final && <>
      {game.round < game.rounds && !ready && !game.demo &&
        <p className="note">{table ? 'Waiting for all players to reconnect.' : 'Waiting for four players to be online.'}</p>}
      {host ? <>
        <button className="primary" disabled={game.round < game.rounds && !ready && !game.demo}
          onClick={() => send('next')}>{game.round < game.rounds ? 'Next round' : 'Show standings'}</button>
        {!ready && !table && !game.demo && game.round < game.rounds &&
          <button className="mt-4" onClick={() => send('end')}>End match</button>}
      </> : <p className="note">Waiting for the host to continue.</p>}
    </>}
    {final && !table && (host ? <>
      {(ready || game.demo) && <button className="primary" onClick={() => send('replay')}>Play again</button>}
      {!game.demo && <button className="mt-4" onClick={() => send('lobby')}>Back to lobby</button>}
    </> : <p>Waiting for the host.</p>)}
  </>
}

export default function Round({ room, id, send, status, leave }) {
  const game = room.game
  const phase = game.phase
  const host = room.host === id
  const timed = !['finished', 'paused', 'waiting', 'reveal'].includes(phase)
  return <>
    <div className="flex justify-between items-center mb-4">
      <b>{game.demo ? 'Solo demo' : room.table?.label || room.code} · Round {game.round}/{game.rounds}</b>
      {timed && <Clock key={phase} endsAt={game.endsAt}/>}
    </div>
    {status && <p role="status">{status}</p>}
    <section className="paper">
      <h1 className="font-black text-2xl">{headings[phase]}</h1>
      {phase === 'paused' && <>
        <p className="note">Match paused. The next round starts when four players are online.</p>
        {host && <button className="primary" onClick={() => send('end')}>End match</button>}
      </>}
      {phase === 'waiting' && <p className="note">You reconnected after this round began. You’ll play in the next round.</p>}
      {game.myVote && <div role="status" className="picked rounded-xl mt-3 p-2 break-words">
        <b>✓ You voted for {game.names[game.myVote]}</b><div className="text-sm">Vote locked</div>
      </div>}
      {game.role && <>
        <p className="note">You’re {game.role === 'Employee' ? 'an employee' : 'the imposter'}</p>
        <p className="mt-4 text-lg">{game.situation || 'Category · ' + game.category}</p>
      </>}
      {phase === 'react' && <Reaction game={game} send={send}/>}
      {['discuss','vote'].includes(phase) && <Clues game={game} id={id} send={send}/>}
      {game.demo && phase === 'discuss' &&
        <button className="primary mt-4" onClick={() => send('skip')}>Skip to voting</button>}
      {phase === 'guess' && (!game.choices ? <p className="note">The imposter is guessing. Keep quiet!</p>
        : game.locked ? <p className="note">Guess locked.</p> : <>
          <p className="mt-3">You were caught! What happened?</p>
          {game.choices.map(choice => <button key={choice} className="choice selectable"
            onClick={() => send('guess', { choice })}>{choice}</button>)}
        </>)}
      {game.points && <Results table={room.table} game={game} host={host} send={send} ready={room.ready} id={id}/>}
    </section>
    {(!room.table || phase === 'finished' && (!room.table.winners.includes(id) || room.table.final)) && <button className="mt-6 underline" onClick={leave}>{game.demo ? 'Exit demo' : 'Leave room'}</button>}
  </>
}
