export interface CalendarNote {
  id: number
  date: string // YYYY-MM-DD
  title: string
  color: string
}

export interface CalendarNoteCreateInput {
  date: string
  title: string
  color: string
}
