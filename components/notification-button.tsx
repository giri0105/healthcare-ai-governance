"use client"

import { useState, useEffect } from "react"
import { Bell, CheckCircle2, AlertTriangle, ShieldAlert } from "lucide-react"
import { API_ENDPOINTS } from "@/lib/config"
import { Button } from "@/components/ui/button"
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu"
import { Badge } from "@/components/ui/badge"
import { ScrollArea } from "@/components/ui/scroll-area"
import { useRouter } from "next/navigation"

interface Notification {
  id: string
  type: string
  priority: string
  title: string
  message: string
  created_at: string
  read: boolean
  action_url: string
  metadata: any
}

export function NotificationButton() {
  const [notifications, setNotifications] = useState<Notification[]>([])
  const [unreadCount, setUnreadCount] = useState(0)
  const [isLoading, setIsLoading] = useState(false)
  const router = useRouter()

  // Fetch notifications
  const fetchNotifications = async () => {
    try {
      const response = await fetch(`${API_ENDPOINTS.notifications.list}?limit=20`, {
        method: "GET",
        headers: {
          "Content-Type": "application/json",
        },
      })
      if (response.ok) {
        const data = await response.json()
        setNotifications(data)
        setUnreadCount(data.filter((n: Notification) => !n.read).length)
      } else {
        console.warn("Notifications API returned error:", response.status)
        // Set empty array on error to prevent showing errors in UI
        setNotifications([])
        setUnreadCount(0)
      }
    } catch (error) {
      console.warn("Notifications service unavailable:", error)
      // Silently fail - don't show error to user
      setNotifications([])
      setUnreadCount(0)
    }
  }

  // Fetch on mount and poll every 30 seconds
  useEffect(() => {
    fetchNotifications()
    const interval = setInterval(fetchNotifications, 30000)
    return () => clearInterval(interval)
  }, [])

  const handleNotificationClick = async (notification: Notification) => {
    // Mark as read
    try {
      await fetch(API_ENDPOINTS.notifications.markRead(notification.id), {
        method: "POST",
      })
    } catch (error) {
      console.error("Failed to mark notification as read:", error)
    }

    // Navigate to the action URL
    if (notification.action_url) {
      router.push(notification.action_url)
    }
  }

  const getPriorityIcon = (priority: string) => {
    switch (priority) {
      case "critical":
        return <ShieldAlert className="h-4 w-4 text-destructive" />
      case "high":
        return <AlertTriangle className="h-4 w-4 text-warning" />
      default:
        return <CheckCircle2 className="h-4 w-4 text-primary" />
    }
  }

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case "critical":
        return "border-l-destructive"
      case "high":
        return "border-l-warning"
      case "medium":
        return "border-l-primary"
      default:
        return "border-l-muted"
    }
  }

  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button variant="ghost" size="icon" className="relative">
          <Bell className="h-5 w-5" />
          {unreadCount > 0 && (
            <Badge
              variant="destructive"
              className="absolute -right-1 -top-1 h-5 w-5 rounded-full p-0 text-xs flex items-center justify-center"
            >
              {unreadCount > 9 ? "9+" : unreadCount}
            </Badge>
          )}
          <span className="sr-only">Notifications</span>
        </Button>
      </DropdownMenuTrigger>
      
      <DropdownMenuContent align="end" className="w-[380px]">
        <div className="flex items-center justify-between px-4 py-2 border-b">
          <h3 className="font-semibold">Notifications</h3>
          {unreadCount > 0 && (
            <Badge variant="secondary" className="text-xs">
              {unreadCount} new
            </Badge>
          )}
        </div>

        <ScrollArea className="h-[400px]">
          {notifications.length === 0 ? (
            <div className="py-8 px-4 text-center text-sm text-muted-foreground">
              <Bell className="mx-auto h-8 w-8 mb-2 text-muted-foreground/50" />
              <p>No notifications</p>
            </div>
          ) : (
            <div className="py-2">
              {notifications.map((notification, index) => (
                <div key={notification.id}>
                  <DropdownMenuItem
                    className={`flex flex-col items-start p-4 cursor-pointer border-l-4 ${getPriorityColor(notification.priority)} ${
                      !notification.read ? "bg-muted/50" : ""
                    }`}
                    onClick={() => handleNotificationClick(notification)}
                  >
                    <div className="flex items-start gap-3 w-full">
                      {getPriorityIcon(notification.priority)}
                      <div className="flex-1 min-w-0">
                        <p className="font-medium text-sm leading-tight">
                          {notification.title}
                        </p>
                        <p className="text-xs text-muted-foreground mt-1">
                          {notification.message}
                        </p>
                        <p className="text-xs text-muted-foreground mt-1">
                          {new Date(notification.created_at).toLocaleString()}
                        </p>
                      </div>
                      {!notification.read && (
                        <div className="h-2 w-2 rounded-full bg-primary flex-shrink-0 mt-1" />
                      )}
                    </div>
                  </DropdownMenuItem>
                  {index < notifications.length - 1 && <DropdownMenuSeparator />}
                </div>
              ))}
            </div>
          )}
        </ScrollArea>

        {notifications.length > 0 && (
          <>
            <DropdownMenuSeparator />
            <div className="p-2">
              <Button
                variant="outline"
                className="w-full"
                size="sm"
                onClick={() => router.push("/notifications")}
              >
                View All Notifications
              </Button>
            </div>
          </>
        )}
      </DropdownMenuContent>
    </DropdownMenu>
  )
}
