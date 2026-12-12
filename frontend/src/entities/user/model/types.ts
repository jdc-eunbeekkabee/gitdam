export interface User {
  userId: string;
  email: string;
  nickname: string;
}

export interface SignInInput {
  email: string;
  password: string;
}

export interface SignUpInput extends SignInInput {
  nickname: string;
}
