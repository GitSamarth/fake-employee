import { useEffect, useRef, useState } from 'react'

const key = 'fake-employee-seat'
// One public Render origin is enough for HTTP and secure WebSockets.
const api = import.meta.env.VITE_API_URL?.trim().replace(/\/+$/, '')
const url = import.meta.env.VITE_WS_URL?.trim() ||
  (api && api.replace(/^http/, 'ws') + '/ws') ||
  (location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/ws'

export function useRoom() {
  const [room, setRoom] = useState(null)
  const [id, setId] = useState(null)
  const [status, setStatus] = useState('')
  const [error, setError] = useState('')
  const current = useRef(null)
  const retry = useRef(null)

  function reset() {
    clearTimeout(retry.current)
    current.current = null
    sessionStorage.removeItem(key)
    setRoom(null)
    setId(null)
    setStatus('')
  }

  function connect(request) {
    setError('')
    setStatus(request.type === 'resume' ? 'Reconnecting…' : 'Connecting…')
    const socket = new WebSocket(url)
    current.current = socket
    socket.onopen = () => socket.send(JSON.stringify(request))
    socket.onmessage = event => {
      if (current.current !== socket) return
      const data = JSON.parse(event.data)
      if (data.type === 'error') {
        reset()
        setError(data.message)
      } else if (data.type === 'seat') {
        sessionStorage.setItem(key, JSON.stringify({ ...data, type: 'resume' }))
        setId(data.id)
      } else if (data.type === 'lobby') {
        if (data.game) data.game.endsAt = Date.now() + data.game.remaining * 1000
        setRoom(data)
        setStatus('')
      }
    }
    socket.onclose = () => {
      if (current.current !== socket) return
      const seat = sessionStorage.getItem(key)
      if (seat) {
        setStatus('Reconnecting…')
        retry.current = setTimeout(() => connect(JSON.parse(seat)), 1500)
      } else {
        reset()
        setError(api ? 'Server waking up or unavailable. Try again in a moment.' : 'Cannot connect. Check the server and Wi-Fi.')
      }
    }
  }

  useEffect(() => {
    // Start waking an idle backend while the player reads the home screen.
    if (api) fetch(api + '/health').catch(() => {})
    const seat = sessionStorage.getItem(key)
    if (seat) connect(JSON.parse(seat))
    return () => {
      clearTimeout(retry.current)
      current.current?.close()
      current.current = null
    }
  }, [])

  function leave() {
    const socket = current.current
    if (socket?.readyState === WebSocket.OPEN) {
      socket.send(JSON.stringify({ type: "leave" }))
    } else {
      socket?.close()
    }
    reset()
    setError('')
  }
  function send(type, fields = {}) {
    const socket = current.current
    if (socket?.readyState === WebSocket.OPEN) {
      socket.send(JSON.stringify({ type, round: room?.game?.round, ...fields }))
    }
  }
  return { room, id, status, error, connect, leave, send }
}
