export type Me = {
  id: string;
  public_name: string | null;
  identity_type: string | null;
  age: number | null;
  headline: string | null;
  bio: string | null;
  occupation: string | null;
  city: string | null;
  gender: string | null;
  onboarding_completed: boolean;
  photo_url: string | null;
  is_admin?: boolean;
  account_status: string;
  settings: Record<string, unknown>;
  preferences: {
    min_age: number;
    max_age: number;
    max_distance_km: number;
    preferred_genders: string[];
    intentions: string[];
    discovery_mode: "GPS" | "CITY";
    city_filter: string | null;
  };
};

export type PersonCard = {
  id: string;
  public_name: string | null;
  age: number | null;
  headline: string | null;
  city: string | null;
  occupation?: string | null;
  intentions?: string[];
  shared_interests?: string[];
  approximate_distance_km?: number | null;
  photo_url: string | null;
  request_id?: string;
};

export type Post = {
  id: string;
  kind: "PHOTO" | "TEXT";
  body: string | null;
  caption: string | null;
  created_at: string;
  author: PersonCard;
  images: { id: string; url: string | null; thumb_url: string | null }[];
};

export type ProfilePhoto = {
  id: string;
  url: string | null;
  thumb_url: string | null;
  is_primary: boolean;
};

export type Profile = {
  id: string;
  public_name: string | null;
  age: number | null;
  headline: string | null;
  city: string | null;
  occupation: string | null;
  company?: string | null;
  bio?: string | null;
  gender?: string | null;
  intentions: string[];
  interests: string[];
  interest_ids?: string[];
  photo_url: string | null;
  photos: ProfilePhoto[];
  photo_count: number;
  text_count: number;
  post_count: number;
  connection_count: number;
  posts_locked: boolean;
  relationship: "self" | "connected" | "outgoing" | "incoming" | "none";
  request_id: string | null;
  conversation_id: string | null;
  visibility: "owner" | "connected" | "preview";
  telegram?: { username: string | null; first_name: string | null };
  birth_date?: string | null;
  first_name?: string | null;
  last_name?: string | null;
  identity_type?: string | null;
  completion?: number;
  completion_missing?: string[];
  settings?: {
    telegram_profile_shared?: boolean;
    anonymous_enabled?: boolean;
    discovery_availability?: string | null;
    notify_messages?: boolean;
    notify_anonymous?: boolean;
    notify_connection_requests?: boolean;
  };
};
