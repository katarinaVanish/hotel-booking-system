from app.application.use_cases.create_notification import (
    CreateNotification,
)


class GetUserNotifications:

    def __init__(self, repository):
        self.repository = repository

    def execute(self, user_id):
        notifications = self.repository.get_by_user_id(user_id)

        return [
            CreateNotification._to_dto(notification)
            for notification in notifications
        ]