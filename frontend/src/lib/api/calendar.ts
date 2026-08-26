import { apiFetch } from '@/lib/api/client'
import type { CalendarEvent } from '@/lib/types/calendarEvent'

export function getEventsInRange(dateFrom: string, dateTo: string): Promise<CalendarEvent[]> {
  return apiFetch<CalendarEvent[]>(`/api/calendar/events?date_from=${dateFrom}&date_to=${dateTo}`)
}
