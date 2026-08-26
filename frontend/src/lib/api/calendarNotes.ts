import { apiFetch } from '@/lib/api/client'
import type { CalendarNote, CalendarNoteCreateInput } from '@/lib/types/calendarNote'

export function getNotesInRange(dateFrom: string, dateTo: string): Promise<CalendarNote[]> {
  return apiFetch<CalendarNote[]>(`/api/calendar-notes?date_from=${dateFrom}&date_to=${dateTo}`)
}

export function createNote(data: CalendarNoteCreateInput): Promise<CalendarNote> {
  return apiFetch<CalendarNote>('/api/calendar-notes', { method: 'POST', body: JSON.stringify(data) })
}

export function deleteNote(id: number): Promise<void> {
  return apiFetch<void>(`/api/calendar-notes/${id}`, { method: 'DELETE' })
}
