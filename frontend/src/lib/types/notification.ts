export type NotificationType =
  | 'budget_exceeded'
  | 'upcoming_payment'
  | 'trial_ending'
  | 'goal_completed'
  | 'subscription_renewal'

export interface Notification {
  id: number
  type: NotificationType
  title: string
  message: string
  is_read: boolean
  date: string
}
