# Social Discovery --- Telegram Mini App

## Full Product Requirements Document, Technical Blueprint & Grok Implementation Plan

**Version:** 1.1\
**Date:** December 28, 2026\
**Status:** Product decisions confirmed; implementation specification\
**Platform:** Telegram Mini App\
**Product category:** Dating, social networking, private photo sharing,
anonymous messaging

------------------------------------------------------------------------

# 1. Executive Summary

Build a Telegram Mini App that combines three complementary experiences:

1.  **Dating and social discovery:** People discover others nearby
    through a visual, card-based experience inspired by Bumble.
2.  **Private social networking:** Users maintain private profiles,
    share image-only posts, and connect through a mutual relationship
    model.
3.  **Anonymous communication:** Anyone with a user's personal anonymous
    link can send a message. The recipient can reply anonymously, and
    both participants can later agree to reveal their identities.

The product is both a dating platform and a social network. It must not
force users into a dating-only experience. Users can express multiple
intentions, including dating, friendship, networking, and meeting new
people.

Telegram provides authentication and the Mini App entry point. Telegram
identity is private by default and is never automatically exposed in the
public-facing application.

The application should feel like a polished, independent mobile social
product rather than a traditional Telegram bot.

## 1.1 Product Vision

Create a private social discovery platform where people can discover one
another, build trusted connections, share personal moments, communicate
privately, and interact anonymously when they prefer not to reveal their
identity.

## 1.2 Product Principles

-   Privacy by default.
-   Adults only: users must be at least 18.
-   Users control their public identity and profile visibility.
-   Telegram identity is private unless explicitly shared.
-   Connections are mutual and require acceptance.
-   Private posts are visible only to accepted connections and their
    owner.
-   No likes, comments, public shares, or public view counts on posts.
-   Anonymous identity is protected unless both parties explicitly
    consent to reveal.
-   Exact user coordinates are never exposed to other users.
-   Safety, reporting, blocking, and moderation are core product
    capabilities, not later add-ons.
-   Engagement should come from meaningful interactions, not fake
    activity or manipulative mechanics.

# 2. Confirmed Product Decisions

These decisions are final baseline requirements.

  -----------------------------------------------------------------------
  Decision                            Confirmed direction
  ----------------------------------- -----------------------------------
  Product positioning                 Dating and social networking are
                                      equally important

  Discovery                           Both GPS-based and city-based
                                      discovery

  Anonymous identity reveal           Mutual consent, followed by a
                                      connection request

  Public identity                     Each user chooses real name or
                                      nickname

  Account privacy                     Private by default, with a limited
                                      discovery preview

  Relationship model                  Mutual connections; no independent
                                      one-way following

  Posts                               Image-only in MVP; private to
                                      accepted connections

  Post interactions                   No likes, comments, or public
                                      shares

  Telegram identity                   Hidden by default; optional
                                      explicit sharing

  Normal messaging                    Available only to accepted
                                      connections

  Anonymous messaging                 Available through a personal
                                      shareable link
  -----------------------------------------------------------------------

## 2.1 Anonymous Reveal Decision

When both participants consent to reveal identities:

1.  Both application identities become visible to one another.
2.  The system initiates a connection request.
3.  The recipient of the request must accept it.
4.  Normal chat becomes available only after the connection is accepted.
5.  The anonymous conversation remains identifiable as an anonymous
    conversation in the historical record; it must not be silently
    reclassified.

If either participant rejects or does not accept the reveal request, the
conversation remains anonymous.

# 3. Target Audience and Use Cases

## 3.1 Target Audience

-   Adults aged 18 and above.
-   People interested in dating.
-   People looking for new friends.
-   People interested in professional or social networking.
-   Telegram users who prefer private, controlled interactions.

## 3.2 User Intentions

Users may select one or more intentions:

-   Dating.
-   Friendship.
-   Networking.
-   Meeting new people.

The product must not assume that every user is looking for a romantic
relationship.

## 3.3 Primary User Journeys

### Journey A: Discover and connect

1.  User opens the Mini App.
2.  User authenticates through Telegram.
3.  User completes their profile and discovery preferences.
4.  User opens Explore.
5.  User discovers an eligible person.
6.  User sends a connection request.
7.  Recipient accepts.
8.  Both become mutual connections.
9.  Both can access each other's private posts and initiate normal chat.

### Journey B: Share a private photo

1.  User opens Home or Profile.
2.  User creates an image post.
3.  The backend validates and stores the image in private object
    storage.
4.  Accepted connections can view the post.
5.  Non-connections, blocked users, and unauthorized visitors cannot
    retrieve the media.

### Journey C: Anonymous message

1.  User A creates and shares a personal anonymous link.
2.  Visitor B opens the link without needing an account.
3.  Visitor B sends a message.
4.  User A receives it in the separate Anonymous Inbox.
5.  User A replies.
6.  Visitor B can continue the conversation using a secure anonymous
    session credential.

### Journey D: Reveal anonymous identities

1.  Either participant requests identity reveal.
2.  The other participant receives an invitation.
3.  Both explicitly accept.
4.  The system reveals both application identities.
5.  A connection request is initiated.
6.  If accepted, normal chat becomes available.

# 4. Authentication, Identity and Onboarding

## 4.1 Telegram Authentication

Use Telegram Mini App authentication.

Requirements:

-   Receive Telegram WebApp `initData`.
-   Validate the signature server-side using Telegram's documented
    validation algorithm.
-   Validate `auth_date` freshness.
-   Reject invalid, expired, or malformed authentication data.
-   Use Telegram user ID as a unique external identity identifier.
-   Create an internal application user ID (UUID).
-   Issue secure application session credentials.
-   Support logout and session revocation.
-   Never trust user IDs or identity attributes supplied independently
    by the frontend.
-   Never expose the Telegram bot token to the frontend.

## 4.2 Telegram Identity Privacy

The following must not be automatically exposed:

-   Telegram username.
-   Telegram first or last name.
-   Telegram profile picture.
-   Telegram user ID.
-   Phone number.

Users may explicitly enable **Share my Telegram profile**. Only then may
the selected Telegram profile information be visible to the audience
defined by the user's sharing setting.

The public application identity is separate from Telegram identity.

## 4.3 Public Identity Choice

Each user chooses one of:

-   **Real name:** Use their chosen real-name display.
-   **Nickname:** Use a nickname as their public display identity.

The choice must be changeable in settings, subject to reasonable abuse
and impersonation controls.

Do not infer or automatically publish a user's legal identity from
Telegram data.

## 4.4 Onboarding Flow

1.  Welcome screen.
2.  Telegram authentication.
3.  18+ eligibility confirmation.
4.  Terms of Service and Privacy Policy acceptance.
5.  Choose real name or nickname.
6.  Enter public display name.
7.  Enter date of birth.
8.  Optional gender selection.
9.  Upload profile picture.
10. Add headline or job title.
11. Select city.
12. Select one or more intentions.
13. Configure discovery preferences.
14. Configure location mode.
15. Review profile preview.
16. Enter the application.

Optional fields should not unnecessarily block onboarding.

## 4.5 Age Calculation

-   Store date of birth privately.
-   Calculate age on the backend.
-   Do not accept a manually entered age as authoritative.
-   Enforce the 18+ requirement server-side.
-   Do not expose full birth date through public or connected-user APIs.
-   Recalculate age when needed rather than storing a manually editable
    age field.

# 5. User Profiles and Privacy

## 5.1 Discovery Card: Primary Attributes

The first-view discovery card must emphasize four attributes:

1.  Profile picture.
2.  Public name or nickname.
3.  Calculated age.
4.  Job title, professional identity, or custom headline.

Secondary information may include:

-   City or approximate distance.
-   Shared interests.
-   Selected intentions.

The four primary attributes must remain visually dominant.

## 5.2 Profile Fields

Suggested fields:

-   Public display name.
-   Identity type: real name or nickname.
-   First and last name, where applicable.
-   Date of birth.
-   Calculated age.
-   Gender (optional).
-   Headline.
-   Bio.
-   Occupation.
-   Company (optional).
-   City.
-   Profile picture.
-   Additional profile pictures.
-   Interests and hobbies.
-   Relationship/social intentions.
-   Discovery preferences.
-   Privacy settings.

## 5.3 Visibility Layers

  -----------------------------------------------------------------------
  Information            Everyone /           Accepted              Owner
                  discovery preview        connections 
  -------------- ------------------ ------------------ ------------------
  Public name or                Yes                Yes                Yes
  nickname                                             

  Age                           Yes                Yes                Yes

  Primary                       Yes                Yes                Yes
  profile                                              
  picture                                              

  Headline / job                Yes                Yes                Yes
  title                                                

  Full bio                       No                Yes                Yes

  Private posts                  No                Yes                Yes

  Exact birthday                 No                 No                Yes

  Telegram           No by default;      Optional, per                Yes
  identity       only if explicitly            setting 
                             shared                    

  Precise                     Never              Never                Yes
  coordinates                                          
  -----------------------------------------------------------------------

A private account can still have a limited discovery preview. The
preview is not permission to view private posts or all profile details.

## 5.4 Profile Availability

Users can choose:

-   **Active:** Eligible to appear in discovery.
-   **Paused:** Temporarily excluded from discovery.
-   **Hidden:** Not discoverable.

Disabling discovery must not automatically remove existing connections
or alter private-content access.

# 6. Discovery and Explore

## 6.1 Discovery Interface

Create a card-based interface inspired by the interaction model of
Bumble, without copying its branding or exact visual design.

Each card displays:

-   Large profile picture.
-   Name or nickname.
-   Age.
-   Headline/job title.
-   Optional approximate distance.
-   Optional shared interests.
-   Optional intention tags.

Actions:

-   Connect.
-   Skip.
-   Open full discovery profile.
-   Report.
-   Block.

Support swipe gestures and explicit action buttons.

## 6.2 Location Modes

Users can choose either GPS-based or city-based discovery.

### GPS mode

-   Ask for location permission explicitly.
-   Obtain coordinates using browser location APIs.
-   Store coordinates securely.
-   Use PostGIS for geographical filtering.
-   Display approximate distance only.
-   Never reveal exact coordinates, precise location, or home address.
-   Do not expose real-time location to other users.

### City mode

-   Allow manual city selection.
-   Discover users associated with the selected city.
-   Do not require GPS permission.
-   Allow users to change their selected city.

Users must be able to switch modes or disable location-based discovery.

## 6.3 Discovery Preferences

Support:

-   Minimum age.
-   Maximum age.
-   Maximum distance.
-   Preferred genders, where applicable.
-   Interests.
-   Dating, friendship, and networking intentions.
-   GPS or city discovery mode.

Respect applicable mutual preferences. Do not expose sensitive
preference settings unnecessarily.

## 6.4 Discovery Exclusions

Exclude:

-   Blocked users.
-   Existing connections.
-   Users who disabled discovery.
-   Users outside applicable age and preference constraints.
-   Ineligible or suspended accounts.
-   Users who have already been skipped during a configurable exclusion
    period.

Do not repeatedly show the same profiles without a defined
re-eligibility policy.

## 6.5 Initial Ranking

Use a configurable ranking model based on:

-   Geographic distance.
-   Mutual preference compatibility.
-   Shared interests.
-   Profile completeness.
-   Recent activity.
-   Intention compatibility.

Keep ranking modular so more advanced recommendation systems can be
introduced later.

Use cursor-based pagination.

# 7. Mutual Connection System

## 7.1 Core Rule

Every accepted relationship is mutual.

A connection between A and B means:

-   A is connected to B.
-   B is connected to A.

There is no independent one-way following system.

Followers and following are two ways of representing the same accepted
connection set. Counts should be derived from the connection table.

## 7.2 Connection Request Lifecycle

1.  User A sends a request to User B.
2.  User B receives a notification.
3.  User B accepts or rejects.
4.  User A may cancel a pending outgoing request.
5.  On acceptance, exactly one mutual connection is created.
6.  Both users gain access to each other's private posts.
7.  Both users can initiate normal chat.

## 7.3 States

Suggested request states:

-   PENDING.
-   ACCEPTED.
-   REJECTED.
-   CANCELLED.

Connection existence should be represented by the accepted connection
record, not by duplicate independent follower records.

## 7.4 Invariants

-   No self-connections.
-   No duplicate connections.
-   No connection without acceptance.
-   At most one active request for a directional pair.
-   No new request when already connected.
-   Blocking prevents new relationships and communication.
-   Removing a connection revokes private-content access.
-   Operations must be transactionally safe.

# 8. Private Social Feed and Photo Sharing

## 8.1 Posts

MVP content is image-only.

Support:

-   Single-image posts.
-   Multiple-image carousel posts.
-   Optional caption.
-   Publication timestamp.
-   Owner ID.

No video support in MVP.

## 8.2 Deliberate Interaction Restrictions

Do not implement:

-   Likes.
-   Comments.
-   Public shares.
-   Public view counts.

The feed is intended for private sharing with trusted connections, not
public engagement metrics.

## 8.3 Feed Behavior

-   Show posts from accepted connections.
-   Sort newest first by default.
-   Support cursor-based pagination.
-   Show author information and publication date.
-   Allow navigation to the author's profile.
-   Include loading, empty, and error states.

## 8.4 Media Security

-   Store media in private S3-compatible object storage.
-   Validate MIME type and actual file content.
-   Apply file-size and dimension limits.
-   Compress images and generate thumbnails.
-   Strip unnecessary EXIF metadata, especially geolocation.
-   Use short-lived signed URLs or authenticated media delivery.
-   Never use permanent public media URLs for private content.
-   Authorize every media request.
-   Revoke access immediately when a connection is removed or blocked,
    subject to the lifetime of already-issued short-lived URLs.

Only the post owner and currently accepted connections may access
private post media.

# 9. Normal Messaging

## 9.1 Access Rules

Normal one-to-one chat is available only between accepted connections.

Non-connections cannot initiate normal messages.

Blocking must immediately prevent communication.

Connection removal must prevent new messages according to the product's
messaging policy. Historical message retention and access behavior must
be explicitly defined.

## 9.2 MVP Features

-   One-to-one conversations.
-   Text messages.
-   Optional image messages if media authorization is ready.
-   Message timestamps.
-   Read receipts.
-   Unread counts.
-   Conversation list.
-   Message pagination.
-   Typing indicators.
-   Reconnection support.
-   Message delivery acknowledgements.

## 9.3 Real-Time Delivery

Use authenticated WebSockets for real-time events.

Persistent database records remain the source of truth. WebSocket
delivery must not bypass authorization.

Support duplicate-delivery protection and reliable reconnection.

# 10. Anonymous Messaging

## 10.1 Personal Anonymous Link

Every user can generate a unique shareable anonymous URL.

Example:

`https://yourdomain.com/a/{secure-token}`

Users can share it through Telegram, Instagram, WhatsApp, or other
channels.

Requirements:

-   Cryptographically secure random tokens.
-   Store only token hashes.
-   Link rotation.
-   Link disabling.
-   Anonymous inbox enable/disable control.
-   Public landing page outside Telegram.
-   Do not expose recipient internal database IDs in the URL.

Rotating a link should not automatically destroy existing conversations.

## 10.2 Anonymous Visitor

An anonymous visitor does not need a Telegram account to send a message.

The system creates an anonymous session containing:

-   Session ID.
-   Secure session token.
-   Recipient ID.
-   Created timestamp.
-   Last activity timestamp.
-   Session status.

Store token hashes, not raw tokens.

Use secure persistent session credentials so the visitor can return and
continue the conversation.

Collect only the minimum technical metadata needed for abuse prevention.
Document access controls and retention periods. Do not expose sender
metadata to the recipient.

## 10.3 Anonymous Inbox

Provide a separate Anonymous section within Chats.

It contains:

-   Anonymous conversation list.
-   Unread indicators.
-   Message timestamps.
-   Anonymous session representation.
-   Reply functionality.
-   Report and block controls.
-   Archive/delete actions.

Never display a fabricated or misleading real-person identity.

## 10.4 Anonymous Conversation

Both parties can exchange messages without revealing application
identities.

The recipient can reply anonymously.

Anonymous sessions must be isolated from normal account identities until
a valid reveal workflow completes.

## 10.5 Identity Reveal Workflow

States:

-   NONE.
-   REQUESTED.
-   ACCEPTED.
-   REJECTED.
-   EXPIRED.

Rules:

1.  Either participant may request identity reveal.
2.  The other participant must explicitly accept.
3.  Both participants must consent.
4.  A public anonymous visitor must authenticate through Telegram before
    claiming the session for reveal.
5.  Session ownership must be proven using the secure session
    credential.
6.  On mutual consent, reveal both application identities.
7.  Initiate a connection request.
8.  Normal chat becomes available only after the connection is accepted.
9.  If the users are already connected, allow the anonymous conversation
    to be associated with an existing normal conversation only after
    mutual reveal consent.
10. Preserve historical anonymous messages and their original
    classification.
11. Never reveal identities unilaterally.
12. Rejecting reveal must not disclose identity.
13. Prevent duplicate or expired reveal requests.
14. Blocking or revoking a session prevents reveal.

Do not automatically associate an anonymous visitor with a Telegram
account without explicit consent.

## 10.6 Anonymous Abuse Prevention

Implement:

-   Rate limiting.
-   Spam prevention.
-   Message length limits.
-   Link abuse detection.
-   Report functionality.
-   Anonymous session blocking.
-   Recipient-level anonymous messaging controls.
-   Abuse monitoring.
-   Link rotation and disabling.

Do not provide recipients or ordinary administrators with a
deanonymization feature. Any restricted safety investigation must be
governed by documented access controls, retention policies, and audit
logs.

# 11. Navigation and Main Screens

Primary bottom navigation:

1.  Home.
2.  Explore.
3.  Network.
4.  Chats.
5.  Profile.

Chats contains two clearly separated inboxes:

-   Normal.
-   Anonymous.

## 11.1 Home

-   Chronological feed from connections.
-   Image carousels.
-   Post author and date.
-   Profile navigation.
-   Empty-state discovery suggestions.

## 11.2 Explore

-   Discovery cards.
-   Connect and Skip actions.
-   Filters.
-   GPS/city mode.
-   Shared interests and intentions.
-   Loading and empty states.

## 11.3 Network

-   My connections.
-   Incoming requests.
-   Outgoing requests.
-   Search connections.
-   Accept/reject/cancel/remove actions.

## 11.4 Chats

-   Normal conversations.
-   Anonymous inbox.
-   Unread counts.
-   Message search where appropriate.
-   Separate visual treatment for anonymous conversations.

## 11.5 Profile

-   Profile information.
-   Photo grid.
-   Edit profile.
-   Anonymous link management.
-   Privacy settings.
-   Discovery availability.
-   Notification preferences.
-   Account controls.

# 12. Notifications

In-app notifications should support:

-   New connection request.
-   Connection accepted.
-   New normal message.
-   New anonymous message.
-   New anonymous reply.
-   Identity reveal request.
-   Identity reveal accepted.
-   New post from a connection, if enabled.

Telegram bot notifications may be offered as an additional delivery
channel, but the Mini App remains the primary experience.

Users should be able to configure notification preferences.

# 13. Engagement and Retention

Prioritize meaningful engagement.

## MVP

-   Multiple user intentions.
-   Interests and hobbies.
-   Shared-interest indicators.
-   Profile completion.
-   Discovery availability controls.
-   New connection notifications.
-   Anonymous link sharing.

## V1.1

-   Daily discovery recommendations.
-   Profile completion score.
-   Anonymous conversation prompts.
-   Better discovery ranking.
-   Richer notifications.

## V1.2

-   Referral mechanics.
-   Anonymous link customization.
-   Profile analytics.
-   Improved onboarding.

## V2

-   AI-assisted recommendations.
-   Compatibility matching.
-   Advanced discovery.
-   Premium subscriptions, subject to product validation.

Avoid fake users, fabricated activity, manipulative notification
patterns, and artificial engagement loops.

# 14. Safety, Moderation and Account Controls

Safety is mandatory for the first public release.

## 14.1 User Safety

Users can:

-   Block users.
-   Report users.
-   Report posts.
-   Report normal messages.
-   Report anonymous messages.
-   Disable anonymous messages.
-   Rotate anonymous links.
-   Disable discovery.
-   Pause or hide their account.
-   Delete their account.

## 14.2 Blocking

Blocking must prevent, in both directions:

-   Discovery.
-   New connection requests.
-   Normal messaging.
-   Private content access.
-   Anonymous interaction where the relationship can be safely
    associated.

Do not reveal one user's identity to another as a side effect of
blocking.

## 14.3 Reporting

Support reasons:

-   Harassment.
-   Spam.
-   Inappropriate content.
-   Impersonation.
-   Fake profile.
-   Other.

Provide report status and moderator workflows.

## 14.4 Content Moderation

Include image moderation and abuse review processes appropriate to an
adult social/dating platform.

## 14.5 Age Restriction

The platform is 18+.

Enforce age eligibility server-side. Include appropriate age, privacy,
and safety disclosures.

## 14.6 Account Deletion

Implement account deletion with clear user confirmation and documented
handling of records that must be retained for legal, security, or
abuse-prevention reasons.

# 15. Admin Panel

Build a separate web-based admin dashboard.

## 15.1 Roles

-   SUPER_ADMIN.
-   MODERATOR.
-   SUPPORT.
-   ANALYST.

Use server-enforced role-based access control.

## 15.2 Capabilities

-   User search and account management.
-   Suspend and ban accounts.
-   Review reports.
-   Review reported content.
-   Manage moderation actions.
-   Monitor anonymous messaging abuse using restricted, audited
    workflows.
-   View application statistics.
-   Manage discovery configuration.
-   Review audit logs according to permissions.

## 15.3 Analytics

Track:

-   Total users.
-   Daily active users (DAU).
-   Monthly active users (MAU).
-   New registrations.
-   Profile completion rate.
-   Discovery-to-request conversion.
-   Connection acceptance rate.
-   Average connections per user.
-   Connection-to-first-message conversion.
-   Weekly meaningful connections.
-   Posts per active user.
-   Messages per active user.
-   Anonymous messages per user.
-   Anonymous-to-identified conversion.
-   D1, D7, and D30 retention.
-   Report rate.
-   Block rate.

# 16. Technical Architecture

## 16.1 Recommended Stack

  Layer                  Technology
  ---------------------- --------------------------------------
  Mini App frontend      React + TypeScript + Vite
  UI                     Tailwind CSS + shadcn/ui
  Telegram integration   Telegram Mini Apps SDK
  Backend                Python + FastAPI
  ORM                    SQLAlchemy 2
  Migrations             Alembic
  Database               PostgreSQL
  Geospatial             PostGIS
  Cache                  Redis
  Background jobs        Celery + Redis
  Real-time              WebSockets
  Media                  S3-compatible private object storage
  API documentation      OpenAPI
  Backend tests          Pytest
  E2E tests              Playwright
  Deployment             Docker Compose initially

Use compatible stable dependency versions and pin them.

## 16.2 Architecture Style

Use a **modular monolith** for the initial product.

Do not introduce microservices prematurely.

Separate backend domains:

-   Identity.
-   Profiles.
-   Discovery.
-   Connections.
-   Posts.
-   Messaging.
-   Anonymous.
-   Notifications.
-   Moderation.
-   Administration.

Each domain should use clear API, schema, service, repository, and model
boundaries.

## 16.3 Infrastructure

-   Docker Compose for development and initial deployment.
-   PostgreSQL with PostGIS.
-   Redis.
-   Background workers.
-   Private object storage.
-   HTTPS/WSS.
-   Persistent database volumes.
-   Automated backups.
-   Structured logging and monitoring.

# 17. Database Blueprint

Use UUIDs for internal application identifiers. Telegram user IDs are
external identifiers.

Recommended logical tables:

  -----------------------------------------------------------------------
  Domain                              Tables
  ----------------------------------- -----------------------------------
  Identity                            `users`, `user_settings`,
                                      `user_preferences`

  Profiles                            `profile_media`, `interests`,
                                      `user_interests`

  Discovery                           `discovery_actions`,
                                      `user_locations`

  Connections                         `connection_requests`,
                                      `connections`

  Social                              `posts`, `post_media`

  Messaging                           `conversations`,
                                      `conversation_participants`,
                                      `messages`, `message_receipts`

  Anonymous                           `anonymous_links`,
                                      `anonymous_sessions`,
                                      `anonymous_messages`,
                                      `identity_reveal_requests`

  Safety                              `blocks`, `reports`,
                                      `moderation_actions`

  Notifications                       `notifications`,
                                      `notification_preferences`

  Administration                      `admin_users`, `audit_logs`
  -----------------------------------------------------------------------

## 17.1 Important Constraints

1.  `telegram_user_id` must be unique.
2.  A user cannot connect to themselves.
3.  A connection must have a unique canonical user pair.
4.  Only one active request per directional user pair.
5.  A user cannot request a connection from an existing connection.
6.  Only accepted connections can access private posts.
7.  Only conversation participants can access normal messages.
8.  Anonymous session tokens must be hashed at rest.
9.  Identity reveal requires mutual consent.
10. Blocked relationships prevent discovery, new requests, and
    messaging.
11. Age is derived from date of birth.
12. Backend authorization is required on every private operation.
13. Database constraints and backend business rules must agree.

## 17.2 Suggested API Structure

Base path: `/api/v1`

``` text
/auth
  POST /telegram
  POST /logout
  GET  /me

/profiles
  GET    /me
  PATCH  /me
  GET    /{user_id}
  POST   /media
  DELETE /media/{media_id}

/discovery
  GET /people
  POST /actions
  GET /preferences
  PUT /preferences
  PUT /location

/connections
  POST   /requests
  GET    /requests/incoming
  GET    /requests/outgoing
  POST   /requests/{id}/accept
  POST   /requests/{id}/reject
  GET    /
  DELETE /{user_id}

/posts
  POST   /
  GET    /feed
  GET    /{post_id}
  DELETE /{post_id}

/conversations
  GET  /
  POST /{id}/messages

/anonymous
  POST /link
  POST /link/rotate
  POST /public/{token}/messages
  GET  /inbox
  GET  /sessions/{id}
  POST /sessions/{id}/messages
  POST /sessions/{id}/reveal

/notifications
  GET  /
  POST /{id}/read

/safety
  POST /block
  POST /report
```

This is a suggested contract, not a substitute for detailed endpoint
schemas, status codes, validation rules, and authorization policies.

# 18. Non-Functional Requirements

-   Secure authentication.
-   Strict backend authorization.
-   Private media access.
-   HTTPS and WSS.
-   Protection against common web vulnerabilities.
-   Rate limiting.
-   Database indexing.
-   Pagination for large collections.
-   Reliable message persistence and delivery.
-   Responsive mobile interface.
-   Accessible UI.
-   Appropriate data retention and account deletion.
-   Monitoring, backups, and recovery procedures.
-   Documented operational runbooks.

# 19. MVP Scope

## Must Have

1.  Telegram authentication.
2.  User registration and onboarding.
3.  Real-name/nickname choice.
4.  User profiles.
5.  Profile pictures.
6.  Server-calculated age.
7.  GPS and city-based discovery.
8.  Discovery filters.
9.  Connection requests.
10. Mutual connections.
11. Private image posts.
12. Private chronological feed.
13. One-to-one normal chat.
14. Personal anonymous links.
15. Anonymous inbox.
16. Anonymous conversations and replies.
17. Mutual identity reveal.
18. Connection request after reveal.
19. Blocking and reporting.
20. Basic admin panel.
21. Basic analytics.
22. Privacy and account controls.

## Should Have

-   Shared interests.
-   Profile completion indicator.
-   Read receipts.
-   Multiple images per post.
-   Telegram notifications.
-   Activity status.
-   Daily discovery recommendations.

## Future

-   AI-powered recommendations.
-   Advanced compatibility matching.
-   Voice messages.
-   Video support.
-   Group discovery events.
-   Premium subscriptions.
-   Advanced profile analytics.

# 20. Key Product Metrics

## North Star Metric

**Weekly Meaningful Connections (WMC)**

A meaningful connection is an accepted mutual connection where at least
one meaningful interaction occurs during the measurement period.

Define the interaction event precisely in analytics; for example, a
normal message exchange or another explicitly defined meaningful action.

## Supporting Metrics

-   Activation rate.
-   Profile completion rate.
-   Discovery-to-request conversion.
-   Request acceptance rate.
-   Connection-to-first-message conversion.
-   Weekly active connections.
-   Posts per active user.
-   Anonymous message engagement.
-   Anonymous-to-identified conversion.
-   D1/D7/D30 retention.
-   Report rate.
-   Block rate.

Safety metrics must be monitored alongside engagement metrics. Growth
should not be optimized at the expense of user safety.

# 21. UI/UX Direction

Visual identity:

-   Modern.
-   Minimal.
-   Premium.
-   Friendly.
-   Mobile-first.

Design priorities:

-   Large profile photography.
-   Clear typography.
-   Smooth but restrained transitions.
-   Rounded cards.
-   Simple navigation.
-   Minimal clutter.
-   Strong privacy indicators.
-   Light and dark themes.
-   Responsive layouts.

Use Bumble and Instagram as interaction references only. Do not copy
their exact branding, assets, or protected visual identity.

# 22. Definition of Done

The MVP is complete when:

1.  A Telegram user can authenticate and create an account.
2.  The user can choose a real name or nickname.
3.  The user can complete a profile.
4.  The user can discover eligible people through GPS or city mode.
5.  Users can send and accept mutual connection requests.
6.  Connection relationships remain consistent.
7.  Users can publish private image posts.
8.  Only accepted connections can access private posts.
9.  Connected users can communicate normally.
10. Every user can create and share an anonymous link.
11. External visitors can send anonymous messages.
12. Anonymous visitors can continue conversations securely.
13. Recipients can reply anonymously.
14. Both participants must consent before identities are revealed.
15. A connection request is initiated after reveal.
16. Normal chat is available only after connection acceptance.
17. Users can block and report accounts.
18. Admins can moderate the platform.
19. Privacy and authorization rules are enforced server-side.
20. Automated tests cover the critical user journeys.

------------------------------------------------------------------------

# PART II --- IMPLEMENTATION BLUEPRINT

# 23. Platform Architecture

``` text
Telegram Mini App
  React + TypeScript + Vite
  Telegram WebApp SDK
          |
          v
FastAPI Application
  Authentication
  Authorization
  Validation
          |
          +--------------------------+
          |                          |
          v                          v
  Modular Product Domains       Real-time Gateway
  - Identity                    - WebSockets
  - Profiles                    - Message events
  - Discovery                   - Read events
  - Connections                 - Typing events
  - Posts
  - Messaging
  - Anonymous
  - Notifications
  - Moderation
  - Administration
          |
          v
Infrastructure
  PostgreSQL + PostGIS
  Redis
  S3-compatible object storage
  Background workers
  Docker
```

## 23.1 Backend Module Responsibilities

  Module           Responsibility
  ---------------- ------------------------------------------------------
  Identity         Telegram authentication, sessions, account lifecycle
  Profiles         Personal information, media, visibility
  Discovery        Location, filters, recommendations
  Connections      Requests, acceptance, mutual relationships
  Posts            Image publishing and private feed
  Messaging        Normal conversations
  Anonymous        Anonymous links, sessions, reveal
  Notifications    Event creation and delivery
  Moderation       Reports, blocks, safety
  Administration   Admin operations and analytics

## 23.2 Frontend Screen Inventory

### Authentication and onboarding

-   Welcome.
-   Telegram authentication/loading.
-   Eligibility and terms.
-   Identity choice.
-   Profile details.
-   Photo upload.
-   Intentions.
-   Location mode.
-   Discovery preferences.
-   Profile preview.

### Home

-   Feed.
-   Post viewer.
-   Create post.
-   Image carousel.

### Explore

-   Discovery card.
-   Full discovery profile.
-   Filters.
-   Location selection.
-   Discovery settings.

### Network

-   Connections.
-   Incoming requests.
-   Outgoing requests.
-   Connection profile.

### Chats

-   Normal inbox.
-   Normal conversation.
-   Anonymous inbox.
-   Anonymous conversation.
-   Reveal invitation.

### Profile and settings

-   My profile.
-   Edit profile.
-   Photo grid.
-   Anonymous link management.
-   Privacy.
-   Discovery availability.
-   Notifications.
-   Account settings.
-   Account deletion.

### Administration

-   Dashboard.
-   User management.
-   Reports.
-   Moderation queue.
-   Analytics.
-   Audit logs.

# 24. Phased Development Roadmap

Implement sequentially. Do not start a later phase until the current
phase meets its acceptance criteria.

  -----------------------------------------------------------------------
  Phase                   Scope                   Main deliverable
  ----------------------- ----------------------- -----------------------
  00                      Architecture and        Running project and
                          foundation              infrastructure

  01                      Telegram authentication Secure user accounts
                          and onboarding          

  02                      Profiles and discovery  Functional Explore

  03                      Mutual connections      Complete relationship
                                                  engine

  04                      Private social feed     Secure image sharing

  05                      Normal messaging        Real-time
                                                  connected-user chat

  06                      Anonymous messaging     Anonymous sessions and
                                                  mutual reveal

  07                      Admin, safety and       Operational platform
                          engagement              

  08                      Production readiness    Audited, tested release
  -----------------------------------------------------------------------

------------------------------------------------------------------------

# PART III --- GROK MASTER PROMPT

# 25. Master Prompt

Give Grok this prompt once before starting Phase 00.

``` text
# MASTER PROMPT — SOCIAL DISCOVERY TELEGRAM MINI APP

## Your Role

You are acting as:
- Senior Software Architect
- Senior Full-Stack Engineer
- Product Engineer
- Database Architect
- UI/UX Engineer
- Security Engineer
- QA Engineer

Your responsibility is to design and implement a production-quality Telegram Mini App that combines dating, social networking, private photo sharing, and anonymous messaging.

Do not build a simple prototype or a collection of disconnected pages.

Build a coherent, modular, maintainable product with real backend functionality.

## 1. Product Vision

The product combines three major experiences:

1. Dating and social discovery inspired by Bumble.
2. Private social networking and photo sharing inspired by Instagram.
3. Anonymous messaging through personal shareable links.

Users can discover people nearby, send connection requests, establish mutual connections, share private photos, communicate normally, and exchange anonymous messages.

The platform supports dating, friendship, and professional networking.

It is not exclusively a dating application.

## 2. Confirmed Product Decisions

These decisions are final and must not be changed without explicit approval.

Positioning:
Dating and social networking are equally important.

Discovery:
Support both GPS-based and city-based discovery.

Identity:
Users choose between real name and nickname.

Telegram identity is private by default.

Anonymous identity reveal:
Both participants must explicitly consent.
After mutual reveal, a connection request is initiated.
Normal chat becomes available only after connection acceptance.

Account privacy:
All accounts are private by default.
Users may appear in discovery through a limited public preview.
Only accepted connections can view private posts.

Connection model:
All connections are mutual.
There is no independent one-way following system.

Posts:
Image-only in MVP.
Private to accepted connections.
No likes, comments, public shares, or public view counts.

## 3. Technology Stack

Frontend:
- React
- TypeScript
- Vite
- Tailwind CSS
- shadcn/ui
- Telegram Mini Apps SDK

Backend:
- Python
- FastAPI
- SQLAlchemy 2
- Alembic
- Pydantic

Infrastructure:
- PostgreSQL
- PostGIS
- Redis
- Celery
- WebSockets
- S3-compatible object storage
- Docker
- Docker Compose

Testing:
- Pytest
- Playwright
- Frontend component tests

Use current stable compatible dependencies. Pin dependency versions.

## 4. Architecture Requirements

Build a modular monolith initially.

Do not introduce unnecessary microservices.

Backend modules must be logically separated:

- identity
- profiles
- discovery
- connections
- posts
- messaging
- anonymous
- notifications
- moderation
- administration

Use clear separation between:
- API routers.
- Business services.
- Database models.
- Repository/data-access layer.
- Pydantic schemas.
- Authorization policies.

Frontend should use reusable components and a feature-based directory structure.

Use shared API clients, typed responses, centralized error handling, and a consistent state-management strategy.

## 5. Critical Security Requirements

Telegram authentication:
- Validate initData signatures server-side.
- Verify authentication freshness.
- Never trust frontend-supplied Telegram IDs.
- Never expose bot tokens.
- Use internal UUIDs for application identities.

Privacy:
- Never expose exact user coordinates.
- Never expose private Telegram information by default.
- Never expose private post media through permanent public URLs.
- Check authorization on every private resource request.
- Use short-lived signed media URLs or authenticated media delivery.
- Validate ownership and access on every mutation.

Anonymous messaging:
- Use cryptographically secure random session tokens.
- Store token hashes, not raw tokens.
- Separate anonymous identity from recipient-facing user identity.
- Require explicit mutual consent for identity reveal.
- Never reveal IP addresses, Telegram IDs, or sender metadata to recipients.
- Add abuse prevention and rate limits.

General:
- Validate all inputs.
- Prevent IDOR vulnerabilities.
- Protect against SQL injection and common web attacks.
- Apply rate limits.
- Add audit logs for sensitive administrative actions.
- Do not store secrets in source code.

## 6. Product Design Requirements

Create a premium, modern, minimal, mobile-first interface.

The application should feel like a standalone social application, not a traditional Telegram bot.

Design principles:
- Large photographs.
- Excellent typography.
- Smooth transitions.
- Rounded cards.
- Clean navigation.
- Minimal visual clutter.
- Strong privacy indicators.
- Light and dark themes.
- Responsive layouts.

Primary navigation:

1. Home
2. Explore
3. Network
4. Chats
5. Profile

Chats contains:
- Normal Chats.
- Anonymous Inbox.

Avoid copying existing brands' exact designs or assets.

Use original visual branding.

## 7. Business Rules

Discovery:
- Only users with discovery enabled appear.
- Respect age and discovery preferences.
- Exclude blocked users and existing connections.
- Avoid repeatedly showing skipped profiles.
- Do not expose precise location.

Connections:
- One accepted relationship per user pair.
- Requests require acceptance.
- Accepted relationships are mutual.
- Removing a connection revokes private-content access.
- Blocking overrides every other relationship state.

Social:
- Posts contain images only in MVP.
- No likes.
- No comments.
- No public shares.
- No public view counts.
- Only connections can access posts.

Messaging:
- Normal chat requires an accepted connection.
- Anonymous chat uses independent anonymous sessions.
- Anonymous sessions never automatically become normal chats.

Safety:
- 18+ platform.
- Report, block, and moderation capabilities.
- Anonymous messaging can be disabled.
- Users can rotate anonymous links.
- Users can delete their accounts.

## 8. Engineering Standards

- Write clean, typed, maintainable code.
- Use meaningful naming.
- Avoid duplicated business logic.
- Use database constraints where appropriate.
- Use transactions for multi-step operations.
- Add indexes for frequently queried fields.
- Implement pagination.
- Add appropriate logging.
- Provide useful error messages.
- Include automated tests.
- Maintain API documentation.
- Use environment variables for configuration.
- Never silently ignore errors.

Do not create fake backend functionality or mock successful API responses in production code.

## 9. Development Workflow

Work in clearly defined phases.

For every phase:

1. Inspect the existing repository.
2. Understand the current implementation.
3. Identify dependencies and affected modules.
4. Propose the implementation plan.
5. Implement the functionality.
6. Create or update database migrations.
7. Add backend tests.
8. Add frontend tests where appropriate.
9. Run relevant tests.
10. Fix discovered issues.
11. Update documentation.
12. Summarize changed files and outstanding work.

Do not rewrite working modules unnecessarily.

Do not break previously implemented functionality.

Do not move to a new phase until the current phase passes its acceptance criteria.

If a critical requirement is ambiguous, ask before making an irreversible architectural decision.

## 10. Repository Documentation

Maintain these files:

- README.md
- docs/PRD.md
- docs/ARCHITECTURE.md
- docs/DATABASE.md
- docs/API.md
- docs/SECURITY.md
- docs/ROADMAP.md
- docs/DECISIONS.md
- docs/IMPLEMENTATION_STATUS.md

Keep IMPLEMENTATION_STATUS.md updated after every phase.

Document important architectural decisions in DECISIONS.md.

## 11. First Task

Do not start implementing all features immediately.

First inspect the repository and establish:

- Existing files and project structure.
- Existing code and dependencies.
- Existing database infrastructure.
- Missing components.
- Deployment environment, if present.

Then propose the complete technical architecture and implementation plan.

Wait for the next phase-specific instruction before implementing product functionality.

Your ultimate goal is a complete, secure, production-ready Telegram social discovery platform.
```

------------------------------------------------------------------------

# PART IV --- PHASE-SPECIFIC GROK PROMPTS

# 26. Phase 00 --- Architecture and Repository Foundation

``` text
# PHASE 00 — ARCHITECTURE & FOUNDATION

Follow the master prompt.

Your task is to establish the project foundation.

## Step 1: Repository Inspection

Inspect the complete repository.

Identify:
- Existing applications.
- Existing dependencies.
- Existing configurations.
- Existing infrastructure.
- Existing database setup.
- Existing deployment configuration.

Preserve useful existing code.

## Step 2: Project Structure

Establish a modular project structure.

Suggested structure:

backend/
  app/
    api/
    core/
    db/
    models/
    schemas/
    repositories/
    services/
    modules/
      identity/
      profiles/
      discovery/
      connections/
      posts/
      messaging/
      anonymous/
      notifications/
      moderation/
      administration/
  tests/
  alembic/

frontend/
  src/
    app/
    components/
    features/
      auth/
      onboarding/
      home/
      discovery/
      network/
      profile/
      messaging/
      anonymous/
      settings/
    hooks/
    lib/
    services/
    types/

infra/
  docker/
  scripts/

docs/

Adapt the structure when existing project conventions justify a different approach.

## Step 3: Infrastructure

Create:
- Docker Compose.
- PostgreSQL.
- PostGIS extension.
- Redis.
- Backend container.
- Frontend container.
- Environment configuration.
- Health checks.
- Development scripts.

Use persistent volumes for database and Redis where appropriate.

## Step 4: Backend Foundation

Implement:
- FastAPI application.
- Configuration management.
- Database connections.
- SQLAlchemy setup.
- Alembic configuration.
- Structured logging.
- Global exception handling.
- Health endpoints.
- OpenAPI configuration.

## Step 5: Frontend Foundation

Implement:
- React + TypeScript.
- Vite.
- Tailwind CSS.
- shadcn/ui.
- Telegram Mini Apps SDK integration.
- Routing.
- API client.
- Error handling.
- Loading states.
- Theme infrastructure.
- Responsive application shell.

Do not create fake production features.

## Step 6: Documentation

Create the architecture, database, security, roadmap, and implementation-status documents.

## Acceptance Criteria

- Application starts using Docker Compose.
- Backend health endpoint works.
- Frontend loads.
- Database connection works.
- PostGIS is available.
- Redis connection works.
- Alembic migrations can run.
- Environment configuration is documented.
- Basic tests pass.

At the end, provide:
1. Repository structure.
2. Architecture decisions.
3. Commands to run locally.
4. Environment variables required.
5. Tests executed and results.
6. Outstanding issues.

Do not start Phase 01 until this phase is complete.
```

# 27. Phase 01 --- Authentication and Onboarding

``` text
# PHASE 01 — TELEGRAM AUTHENTICATION & ONBOARDING

Implement the complete identity and onboarding experience.

## 1. Telegram Authentication

Implement Telegram Mini App authentication.

Requirements:
- Receive Telegram WebApp initData.
- Validate its signature on the backend using the official Telegram validation algorithm.
- Validate auth_date freshness.
- Reject invalid or expired authentication data.
- Create or retrieve the internal user account.
- Issue secure application authentication credentials.
- Support logout and session revocation.

Never trust frontend-supplied identity fields.

## 2. User Account Model

Implement users and user_settings.

User attributes:

- id: UUID
- telegram_user_id: unique external ID
- telegram_username: private
- public_name
- identity_type: REAL_NAME / NICKNAME
- first_name
- last_name
- birth_date
- gender
- headline
- bio
- occupation
- city
- account_status
- onboarding_completed
- created_at
- updated_at
- last_active_at

Additional settings:
- discovery_enabled
- anonymous_enabled
- telegram_profile_shared
- location_sharing_enabled
- privacy preferences

Use appropriate nullable fields and constraints.

## 3. Onboarding Screens

Implement a polished onboarding flow:

1. Welcome screen.
2. 18+ eligibility confirmation.
3. Terms and privacy consent.
4. Choose real name or nickname.
5. Enter public name.
6. Enter date of birth.
7. Select gender (optional).
8. Upload profile picture.
9. Enter headline.
10. Select city.
11. Choose dating, friendship, and/or networking intentions.
12. Set discovery preferences.
13. Complete onboarding.

Do not require every optional field.

## 4. Age Calculation

Calculate age from birth_date on the backend.

Never accept an arbitrary age from the frontend.

Validate the 18+ requirement using date of birth.

Do not expose full birth dates through public APIs.

## 5. Profile Identity Privacy

Telegram identity must remain private.

Allow users to explicitly enable Telegram profile sharing.

Do not automatically expose their Telegram username or account details.

## 6. Frontend

Implement:
- Login/loading state.
- Authentication errors.
- Onboarding progress.
- Image upload.
- Form validation.
- Back/next navigation.
- Profile preview.
- Mobile-first design.

## 7. Testing

Test:
- Valid Telegram authentication.
- Invalid signature.
- Expired initData.
- Duplicate Telegram account prevention.
- Age calculation.
- Underage registration rejection.
- Name selection.
- Optional onboarding fields.
- Privacy defaults.
- Session revocation.

## Acceptance Criteria

A Telegram user can authenticate, complete onboarding, and enter the application.

All identity and eligibility checks must be enforced server-side.

Update documentation and implementation status.
```

# 28. Phase 02 --- Profiles and Discovery

``` text
# PHASE 02 — USER PROFILES & DISCOVERY ENGINE

Implement profile management and the complete discovery experience.

## 1. Profile Management

Users can:
- Edit public name.
- Change real name/nickname selection.
- Update headline.
- Update bio.
- Update occupation.
- Update city.
- Upload profile pictures.
- Select primary picture.
- Manage interests.
- Manage relationship intentions.
- Manage discovery preferences.

Support multiple profile images.

The primary profile image must be used on discovery cards.

## 2. Profile Visibility

Implement three visibility layers:

PUBLIC PREVIEW:
- Public name.
- Calculated age.
- Primary profile picture.
- Headline.

CONNECTED:
- Full bio.
- Additional profile details.
- Private posts.

OWNER:
- Complete private information.
- Settings.
- Exact location.
- Date of birth.

All authorization must happen server-side.

## 3. Discovery Engine

Build the Explore interface.

Profile cards should prominently display:

1. Profile image.
2. Name.
3. Age.
4. Headline.

Secondary attributes:
- Approximate distance.
- Shared interests.
- City.

Actions:
- Connect.
- Skip.
- Open profile.
- Report.
- Block.

Support both swipe gestures and buttons.

## 4. Location System

Implement two discovery modes.

GPS MODE:
- Ask permission before obtaining location.
- Obtain coordinates through browser location APIs.
- Store coordinates securely.
- Use PostGIS for geographical filtering.
- Never expose exact coordinates.

CITY MODE:
- Allow manual city selection.
- Support discovery within a selected city.
- Do not require GPS permission.

Users must be able to switch modes.

## 5. Discovery Preferences

Implement:
- Minimum age.
- Maximum age.
- Maximum distance.
- Preferred genders (optional).
- Relationship intentions.
- Interests.

Enforce mutual age and discovery preferences where applicable.

## 6. Discovery Ranking

Implement a transparent initial ranking algorithm.

Suggested factors:
- Geographic distance.
- Mutual preference compatibility.
- Shared interests.
- Profile completeness.
- Recent activity.

Use configurable weights.

Avoid showing:
- Existing connections.
- Blocked accounts.
- Users who disabled discovery.
- Ineligible profiles.
- Previously skipped profiles within the configured exclusion window.

Use cursor-based pagination.

## 7. Frontend Screens

Build:
- Explore landing screen.
- Discovery card.
- Full profile preview.
- Filters.
- Discovery settings.
- Location permission screen.
- Empty state.
- Loading and error states.

## 8. Testing

Test location filtering, preference compatibility, discovery ranking, pagination, authorization, blocked-user exclusion, and disabled discovery.

## Acceptance Criteria

Users can discover eligible people through GPS or city mode.

Profile information is correctly restricted.

Discovery works with realistic seeded data.

The interface must be fully functional, not a static mockup.
```

# 29. Phase 03 --- Mutual Connections

``` text
# PHASE 03 — MUTUAL CONNECTION SYSTEM

Implement the mutual connection engine.

## 1. Database

Implement:
- connection_requests
- connections

Connection requests should have:
- sender_id
- receiver_id
- status
- created_at
- responded_at

Supported states:
- PENDING
- ACCEPTED
- REJECTED
- CANCELLED

Connections should have:
- id
- user_a_id
- user_b_id
- created_at

Use canonical user ordering to guarantee one relationship per pair.

## 2. Connection Request Flow

User A sends a request to User B.

User B can:
- Accept.
- Reject.

User A can:
- Cancel a pending request.

On acceptance:
- Create exactly one connection.
- Update request state transactionally.
- Create a notification.
- Enable private content access.
- Enable normal messaging.

## 3. Network Interface

Create three sections:

MY CONNECTIONS:
- List all accepted connections.
- Search connections.
- Open profiles.
- Start chat.
- Remove connection.

INCOMING:
- Pending requests.
- Accept.
- Reject.

OUTGOING:
- Sent requests.
- Cancel request.

## 4. Relationship Invariants

- No self-connections.
- No duplicate connections.
- No connection without acceptance.
- No duplicate active requests.
- No new connection request when already connected.
- Blocking prevents new relationships.
- Removing a connection revokes private content access.

Derive connection and follower counts from the same connection table.

Never maintain independent counters as the source of truth.

## 5. Notifications

Implement in-app notifications for:
- New connection request.
- Request accepted.
- Request rejected (optional).

## 6. Testing

Test all relationship transitions, duplicate requests, simultaneous acceptance, rejection, cancellation, connection removal, block interactions, and concurrent operations.

## Acceptance Criteria

All connection operations are transactionally safe.

Both users see the same mutual relationship.

Private content authorization reflects the current connection state immediately.
```

# 30. Phase 04 --- Private Social Feed

``` text
# PHASE 04 — PRIVATE SOCIAL NETWORK & PHOTO FEED

Implement the private photo-sharing experience.

## 1. Posts

Users can:
- Upload one image.
- Upload multiple images.
- Create a carousel post.
- Add an optional caption.
- Delete their own posts.
- View their own posts.

No video support in MVP.

## 2. Media Infrastructure

Use private S3-compatible storage.

Implement:
- Image validation.
- File-size limits.
- Image compression.
- Thumbnail generation.
- Metadata stripping where appropriate.
- Secure image access.
- Short-lived signed URLs.

Never expose permanent public media URLs.

## 3. Feed

Display posts from accepted connections.

Requirements:
- Newest first.
- Cursor-based pagination.
- Multiple-image carousel.
- Author information.
- Publication date.
- Loading and empty states.

## 4. Privacy

Only:
- The post owner.
- Currently accepted connections.

can access private post media.

Check access on every request.

Removing a connection must revoke access.

Blocking must revoke access immediately.

## 5. Deliberate Product Restrictions

Do not implement:
- Likes.
- Comments.
- Public sharing.
- Public view counts.

Do not add these features automatically.

## 6. Frontend Screens

Build:
- Home feed.
- Create post.
- Image selection.
- Image preview.
- Carousel viewer.
- Personal photo grid.
- Full post viewer.
- Upload progress.
- Error handling.

## 7. Testing

Test:
- Upload validation.
- Multiple images.
- Unauthorized media access.
- Connection removal.
- Blocked users.
- Deleted posts.
- Pagination.
- Storage failure.

## Acceptance Criteria

A user can share images privately with connections.

Non-connections must not be able to retrieve private content, even if they obtain a media identifier or previously issued URL.
```

# 31. Phase 05 --- Normal Messaging

``` text
# PHASE 05 — NORMAL MESSAGING ENGINE

Implement real-time one-to-one messaging.

## 1. Conversation Rules

Normal conversations are available only between accepted connections.

Users cannot initiate normal chats with non-connections.

Removing a connection must prevent new messages according to the product's messaging policy.

Blocking must immediately prevent communication.

## 2. Messaging Infrastructure

Implement:
- conversations
- conversation_participants
- messages
- message_receipts

Support:
- Text messages.
- Image messages if media authorization is ready.
- Message timestamps.
- Read receipts.
- Unread counts.
- Conversation list.
- Message pagination.

## 3. Real-Time Communication

Use WebSockets.

Implement:
- Authenticated WebSocket connections.
- Message delivery.
- Message acknowledgements.
- Read events.
- Typing indicators.
- Reconnection.
- Duplicate delivery protection.

Use persistent database records as the source of truth.

WebSocket events must not bypass authorization.

## 4. Frontend

Create:
- Chat list.
- Conversation screen.
- Message bubbles.
- Message input.
- Read indicators.
- Typing indicators.
- Unread badges.
- Empty states.

## 5. Notifications

Implement notifications for incoming messages.

Support Telegram bot notifications as an optional delivery mechanism.

Respect notification preferences.

## 6. Testing

Test:
- Connection-based authorization.
- Message creation.
- Message ordering.
- WebSocket authentication.
- Reconnection.
- Duplicate messages.
- Read receipts.
- Block behavior.
- Connection removal.

## Acceptance Criteria

Two connected users can communicate in real time.

Messages persist across sessions.

Unauthorized users cannot access conversations or messages.
```

# 32. Phase 06 --- Anonymous Messaging

``` text
# PHASE 06 — ANONYMOUS MESSAGING SYSTEM

Implement the complete anonymous communication subsystem.

This is a critical product differentiator.

Treat anonymous identities as independent from application identities.

## 1. Anonymous Links

Every user can generate a personal anonymous link.

Example:
https://yourdomain.com/a/{secure-token}

Requirements:
- Generate cryptographically secure tokens.
- Store only token hashes.
- Support link rotation.
- Support disabling links.
- Allow users to enable/disable anonymous messages.
- Never expose the recipient's internal database ID.

The public link must work outside Telegram.

Create a public landing page where visitors can send anonymous messages.

## 2. Anonymous Visitors

Anonymous visitors do not need a Telegram account to send messages.

Create an anonymous session.

Each session must have:
- Unique session ID.
- Secure session token.
- Recipient ID.
- Created timestamp.
- Last activity timestamp.
- Status.

Store session-token hashes.

Use secure, persistent session credentials.

Do not expose visitor identity to the recipient.

Collect only the minimum technical metadata needed for abuse prevention and retain it according to a documented policy.

## 3. Anonymous Conversations

Support conversation threads.

An anonymous visitor can:
- Start a conversation.
- Send messages.
- Receive replies.
- Continue the conversation.

The recipient can:
- View anonymous messages.
- Reply anonymously.
- Archive or delete conversations.
- Report abusive content.
- Block an anonymous session.

Anonymous conversations must appear in a separate inbox.

## 4. Anonymous Inbox UI

Create:
- Anonymous inbox.
- Conversation list.
- Anonymous conversation screen.
- Message bubbles.
- Unread counters.
- Reply interface.
- Report and block actions.
- Empty state.

Never display a fake profile identity.

Use a neutral anonymous identity representation.

## 5. Anonymous Link Management

Inside the profile/settings area:

- Display personal anonymous link.
- Copy link.
- Share link using Telegram share functionality where supported.
- Rotate link.
- Disable anonymous messaging.

Rotating a link must not automatically destroy existing anonymous conversations.

## 6. Identity Reveal

Implement a mutual-consent reveal workflow.

States:
- NONE
- REQUESTED
- ACCEPTED
- REJECTED
- EXPIRED

Flow:

1. Either participant requests identity reveal.
2. The other participant receives an invitation.
3. The other participant can accept or reject.
4. If accepted, both application identities are revealed.
5. A connection request is initiated.
6. Normal chat becomes available only after the connection is accepted.

Important edge cases:

- A participant cannot reveal the other person's identity unilaterally.
- A declined request does not reveal either identity.
- Duplicate reveal requests must be prevented.
- Expired invitations must not be accepted.
- Revoked or blocked sessions must not reveal identity.
- A public anonymous visitor must authenticate through Telegram before claiming an existing anonymous session for identity reveal.
- Never automatically associate an anonymous visitor with a Telegram account without explicit consent.

## 7. Conversion to Normal Chat

If the users are already connected, allow the anonymous conversation to be associated with an existing normal conversation only after mutual reveal consent.

Otherwise:
- Create a connection request.
- Wait for acceptance.
- Then enable normal chat.

Preserve the historical anonymous conversation and its original privacy classification.

Do not silently reclassify historical messages.

## 8. Abuse Prevention

Implement:
- Rate limiting.
- Spam prevention.
- Message length limits.
- Link abuse detection.
- Report functionality.
- Anonymous session blocking.
- Recipient-level anonymous messaging controls.
- Abuse monitoring.

Do not provide a deanonymization feature to recipients or ordinary administrators.

Any restricted safety investigation must be governed by documented access controls, retention policies, and audit logs.

## 9. Testing

Test:
- Link generation.
- Token security.
- Anonymous message submission.
- Persistent sessions.
- Anonymous replies.
- Multiple anonymous conversations.
- Session expiration.
- Link rotation.
- Disabled anonymous inbox.
- Mutual reveal consent.
- Rejected reveal.
- Expired reveal.
- Telegram authentication for session claiming.
- Connection request after reveal.
- Block and abuse prevention.

## Acceptance Criteria

An unauthenticated external visitor can send and continue an anonymous conversation.

The recipient cannot identify the visitor.

Both participants must explicitly consent before revealing their identities.

Normal chat is available only after a mutual connection has been established.
```

# 33. Phase 07 --- Admin, Safety and Engagement

``` text
# PHASE 07 — ADMIN PANEL, SAFETY & ENGAGEMENT

Implement the administrative and platform-management layer.

## 1. Admin Authentication

Create a separate administrative authentication and authorization system.

Never grant admin privileges based on a user-controlled frontend field.

Implement roles:
- SUPER_ADMIN
- MODERATOR
- SUPPORT
- ANALYST

Apply role-based permissions.

## 2. Admin Dashboard

Create:
- Total users.
- Daily active users.
- Monthly active users.
- New registrations.
- Profile completion.
- Active connections.
- Connection acceptance rate.
- Messages.
- Anonymous messages.
- Retention.
- Reports.
- Block rates.

Include time filters and charts.

## 3. User Management

Admins can:
- Search users.
- View account status.
- Suspend accounts.
- Ban accounts.
- Review reports.
- Review account history according to their permissions.

Sensitive operations must be audited.

## 4. Moderation

Implement:
- User reports.
- Post reports.
- Message reports.
- Anonymous message reports.
- Block management.
- Report status.
- Moderator notes.
- Resolution actions.

Support reasons:
- Harassment.
- Spam.
- Inappropriate content.
- Impersonation.
- Fake profile.
- Other.

## 5. Account Controls

Users can:
- Disable discovery.
- Pause their account.
- Disable anonymous messages.
- Rotate anonymous links.
- Block accounts.
- Delete accounts.
- Manage notification preferences.

Implement account deletion with documented data-retention exceptions for legally required or safety-related records.

## 6. Engagement Features

Implement:
- Profile completion percentage.
- Shared-interest indicators.
- Daily discovery recommendations.
- Anonymous conversation prompts.
- New connection notifications.
- New post notifications.

Do not introduce manipulative engagement mechanics.

Avoid artificial notifications or fake activity.

## 7. Testing

Test admin permissions, user suspension, report workflows, account deletion, analytics accuracy, and privacy controls.

## Acceptance Criteria

Administrators can manage the platform securely.

Users can control their privacy.

Moderation workflows are functional.

Core engagement metrics are measurable and documented.
```

# 34. Phase 08 --- Production Readiness

``` text
# PHASE 08 — PRODUCTION HARDENING & RELEASE

Prepare the complete platform for production deployment.

Do not introduce unnecessary new product features.

Focus on quality, reliability, security, and performance.

## 1. Security Audit

Review:
- Telegram authentication.
- Session management.
- Authorization.
- Private profile access.
- Private media access.
- Anonymous session security.
- WebSocket authentication.
- Rate limits.
- File uploads.
- Admin permissions.
- IDOR vulnerabilities.
- Input validation.
- Secrets management.

Fix all critical and high-severity vulnerabilities.

## 2. Database Audit

Review:
- Missing indexes.
- Unique constraints.
- Foreign keys.
- Transaction boundaries.
- Query performance.
- Migration integrity.
- Data consistency.
- Deletion behavior.

Run representative EXPLAIN ANALYZE queries.

## 3. Performance

Test:
- Discovery pagination.
- Geographic queries.
- Feed pagination.
- Message retrieval.
- WebSocket concurrency.
- Image upload performance.
- Notification processing.

Optimize bottlenecks based on measurements.

## 4. Reliability

Implement:
- Structured logs.
- Error monitoring.
- Health checks.
- Background job retries.
- Failed job handling.
- Database backups.
- Redis persistence strategy where appropriate.
- Graceful shutdown.
- Recovery documentation.

## 5. Deployment

Prepare:
- Production Docker configuration.
- HTTPS.
- Domain configuration.
- Telegram bot configuration.
- Mini App URL.
- Database migrations.
- Private object storage.
- Redis.
- Background workers.
- Monitoring.

Document rollback procedures.

## 6. Final QA

Run:
- Backend unit tests.
- Backend integration tests.
- Frontend tests.
- End-to-end Playwright tests.
- Security tests.
- Basic load tests.

Test complete user journeys:

1. New Telegram user registers.
2. User completes profile.
3. User discovers another person.
4. User sends connection request.
5. Recipient accepts.
6. Both become connected.
7. User publishes a private post.
8. Connection views the post.
9. Non-connection is denied access.
10. Connected users communicate.
11. User shares anonymous link.
12. External visitor sends anonymous message.
13. Recipient replies.
14. Both agree to reveal identities.
15. Connection request is initiated.
16. Request is accepted.
17. Normal chat becomes available.

## 7. Final Deliverables

Provide:
- Final architecture documentation.
- Database ERD.
- API documentation.
- Deployment guide.
- Environment variable reference.
- Security audit report.
- Test report.
- Known limitations.
- Release checklist.

Do not claim production readiness if critical tests are failing or security requirements remain incomplete.
```

# 35. Engineering Review and Quality-Control Prompt

Use this after every two or three phases, or whenever Grok appears to be
making inconsistent changes.

``` text
# ENGINEERING REVIEW & QUALITY CONTROL

Act as an independent senior engineer reviewing the current implementation.

Do not add new product features.

Inspect the repository and evaluate the current implementation against:

1. The master product requirements.
2. The architecture documentation.
3. The database schema.
4. The implemented API contracts.
5. Security requirements.
6. The current implementation status.

Identify:

- Missing functionality.
- Broken business rules.
- Inconsistent database relationships.
- Duplicated logic.
- Security vulnerabilities.
- Incorrect authorization.
- Incomplete error handling.
- Poor frontend states.
- Missing tests.
- Performance problems.
- Technical debt.

Prioritize findings:

- P0: Critical security or data-integrity issue.
- P1: Core functionality broken.
- P2: Important quality or usability issue.
- P3: Improvement or technical debt.

For every finding, provide:
- File and location.
- Explanation.
- Impact.
- Recommended fix.
- Test required.

Fix P0 and P1 issues first.

Do not perform broad rewrites.

Run relevant tests after changes.

Update docs/IMPLEMENTATION_STATUS.md.

Finish with a concise engineering review report.
```

------------------------------------------------------------------------

# PART V --- PRODUCT RECOMMENDATIONS

# 36. Additional Product Features

These additions are recommended, but they must not displace core MVP
requirements.

## 36.1 Multiple Intentions

Allow users to select multiple intentions:

-   Dating.
-   Friendship.
-   Networking.
-   Meeting new people.

## 36.2 Profile Personality Layer

Allow users to add three or four interests or personal tags.

Display selected tags on discovery cards to help people start
conversations.

## 36.3 Discovery Availability

Provide:

-   Active.
-   Paused.
-   Hidden.

This gives users control without requiring account deletion.

## 36.4 Anonymous Link Customization

Allow users to customize the introductory message on their anonymous
landing page.

## 36.5 Useful Empty States

When users have few connections, show useful next steps:

-   Discovery recommendations.
-   Profile completion suggestions.
-   Anonymous-link sharing.
-   Interest selection.

Never manufacture fake users or activity.

# 37. Release Roadmap

## MVP --- First Release

Authentication, profiles, discovery, connections, private posts, normal
chat, anonymous messaging, moderation, and basic admin.

## V1.1 --- Engagement

Daily discovery, better recommendations, interest matching, richer
notifications, and profile completion.

## V1.2 --- Growth

Referral mechanics, anonymous-link customization, profile analytics, and
improved onboarding.

## V2 --- Intelligence

AI-assisted recommendations, compatibility matching, smarter discovery,
and potential premium features.

# 38. Recommended Development Operating Procedure

1.  Give Grok the Master Prompt.
2.  Ask it to inspect the repository and confirm the architecture.
3.  Review its proposed architecture before allowing implementation.
4.  Execute Phase 00.
5.  Review the code, migrations, tests, and documentation.
6.  Execute Phase 01 only after Phase 00 passes.
7.  Continue phases sequentially.
8.  Run the Engineering Review prompt after every two or three phases.
9.  Do not accept a phase as complete based only on Grok's summary;
    inspect test output and actual implementation.
10. Do not deploy publicly until the production-readiness and safety
    checks pass.

**Recommended first action:** Start with the Master Prompt and Phase 00.
Do not ask Grok to implement all phases in one conversation or one giant
code-generation request.

------------------------------------------------------------------------

# 39. Final Product Goal

Create a private social discovery platform where people can discover
each other, build trusted connections, share personal moments,
communicate privately, and interact anonymously when they prefer not to
reveal their identity.

The product should combine the best interaction patterns of dating apps,
private social networks, and anonymous messaging while maintaining its
own coherent identity, strong privacy model, and safe user experience.
