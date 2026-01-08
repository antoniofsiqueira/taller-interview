import re
import unittest
import uuid


class UsernameException(Exception):
    pass


class PaymentException(Exception):
    pass


class CreditCardException(Exception):
    pass


class Payment:

    def __init__(self, amount, actor, target, note):
        self.id = str(uuid.uuid4())
        self.amount = float(amount)
        self.actor = actor
        self.target = target
        self.note = note


class FriendActivity:
    """Represents a friend addition activity for the feed."""
    
    def __init__(self, user, new_friend):
        self.id = str(uuid.uuid4())
        self.user = user
        self.new_friend = new_friend


class User:

    def __init__(self, username):
        self.credit_card_number = None
        self.balance = 0.0
        self.feed = []  # Store activities (payments and friend additions)
        self.friends = []  # Store friends list

        if self._is_valid_username(username):
            self.username = username
        else:
            raise UsernameException('Username not valid.')

    def retrieve_feed(self):
        """Return the user's activity feed."""
        return self.feed

    def add_friend(self, new_friend):
        """Add a new friend and record the activity."""
        if new_friend not in self.friends:
            self.friends.append(new_friend)
            activity = FriendActivity(self, new_friend)
            self.feed.append(activity)
            # Also add reverse friendship
            if self not in new_friend.friends:
                new_friend.friends.append(self)

    def add_to_balance(self, amount):
        self.balance += float(amount)

    def add_credit_card(self, credit_card_number):
        if self.credit_card_number is not None:
            raise CreditCardException('Only one credit card per user!')

        if self._is_valid_credit_card(credit_card_number):
            self.credit_card_number = credit_card_number

        else:
            raise CreditCardException('Invalid credit card number.')

    def pay(self, target, amount, note):
        """Pay another user using balance if sufficient, otherwise use card."""
        if self.balance >= float(amount):
            return self.pay_with_balance(target, amount, note)
        return self.pay_with_card(target, amount, note)

    def pay_with_card(self, target, amount, note):
        amount = float(amount)

        if self.username == target.username:
            raise PaymentException('User cannot pay themselves.')

        elif amount <= 0.0:
            raise PaymentException('Amount must be a non-negative number.')

        elif self.credit_card_number is None:
            raise PaymentException('Must have a credit card to make a payment.')

        self._charge_credit_card(self.credit_card_number)
        payment = Payment(amount, self, target, note)
        target.add_to_balance(amount)
        
        # Add to both users' feeds
        self.feed.append(payment)
        target.feed.append(payment)

        return payment

    def pay_with_balance(self, target, amount, note):
        """Pay using the user's balance."""
        amount = float(amount)
        
        if self.username == target.username:
            raise PaymentException('User cannot pay themselves.')
        
        if amount <= 0.0:
            raise PaymentException('Amount must be a non-negative number.')
        
        if self.balance < amount:
            raise PaymentException('Insufficient balance.')
        
        # Deduct from balance and create payment
        self.balance -= amount
        payment = Payment(amount, self, target, note)
        target.add_to_balance(amount)
        
        # Add to both users' feeds
        self.feed.append(payment)
        target.feed.append(payment)
        
        return payment

    def _is_valid_credit_card(self, credit_card_number):
        return credit_card_number in ["4111111111111111", "4242424242424242"]

    def _is_valid_username(self, username):
        return re.match('^[A-Za-z0-9_\\-]{4,15}$', username)

    def _charge_credit_card(self, credit_card_number):
        # magic method that charges a credit card thru the card processor
        pass


class MiniVenmo:
    def create_user(self, username, balance, credit_card_number):
        """Create a new user with the given username, balance, and credit card."""
        user = User(username)
        user.add_to_balance(balance)
        user.add_credit_card(credit_card_number)
        return user

    def render_feed(self, feed):
        """Render the feed showing payments and friend activities."""
        for activity in feed:
            if isinstance(activity, Payment):
                print(f"{activity.actor.username} paid {activity.target.username} ${activity.amount:.2f} for {activity.note}")
            elif isinstance(activity, FriendActivity):
                print(f"{activity.user.username} added {activity.new_friend.username} as a friend")

    @classmethod
    def run(cls):
        venmo = cls()

        bobby = venmo.create_user("Bobby", 5.00, "4111111111111111")
        carol = venmo.create_user("Carol", 10.00, "4242424242424242")

        try:
            # should complete using balance
            bobby.pay(carol, 5.00, "Coffee")

            # should complete using card
            carol.pay(bobby, 15.00, "Lunch")
        except PaymentException as e:
            print(e)

        feed = bobby.retrieve_feed()
        venmo.render_feed(feed)

        bobby.add_friend(carol)
        
        # Show feed again with friend activity
        print("\n--- Updated Feed ---")
        venmo.render_feed(bobby.retrieve_feed())


class TestUser(unittest.TestCase):

    def test_this_works(self):
        with self.assertRaises(UsernameException):
            raise UsernameException()


if __name__ == '__main__':
    # Run the MiniVenmo demo
    MiniVenmo.run()
    
    # Uncomment to run tests instead:
    # unittest.main()