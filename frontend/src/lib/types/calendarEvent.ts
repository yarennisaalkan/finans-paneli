export type CalendarEventType = 'subscription' | 'recurring' | 'goal_estimate'

export interface CalendarEvent {
  date: string // YYYY-MM-DD
  type: CalendarEventType
  label: string
  amount: string | null
  category_color: string | null
}
