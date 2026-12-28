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
  caption: string | null;
  created_at: string;
  author: PersonCard;
  images: { id: string; url: string | null; thumb_url: string | null }[];
};
