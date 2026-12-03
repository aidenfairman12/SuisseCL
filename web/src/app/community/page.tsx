import { Redirect } from "@/components/redirect";

// The community study is the home page now; this address stays so older links (the portfolio walk) keep working.
export default function Community() {
  return <Redirect to="/" label="the energy-community study" />;
}
