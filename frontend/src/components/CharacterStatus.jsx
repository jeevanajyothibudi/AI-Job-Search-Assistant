import { useState, useEffect } from "react";
import { apiRequest } from "../api";
import SystemNotification from "./SystemNotification";
import "./CharacterStatus.css";

const RANK_ORDER = ["E", "D", "C", "B", "A", "S"];

export default function CharacterStatus({ isArise = true }) {
  const [rewards, setRewards] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notification, setNotification] = useState(null);

  useEffect(() => {
    let active = true;

    async function fetchRewards() {
      try {
        const [data, user] = await Promise.all([
          apiRequest("/rewards/me"),
          apiRequest("/auth/me"),
        ]);

        if (!active) return;

        setRewards(data);

        // Separate progress history for each user
        const storageKey = `career_progress_${user.id}`;

        let previous = null;

        try {
          previous = JSON.parse(
            localStorage.getItem(storageKey) || "null"
          );
        } catch {
          previous = null;
        }

        if (previous) {
          const oldRank = RANK_ORDER.indexOf(previous.rank);
          const newRank = RANK_ORDER.indexOf(data.rank);

          // Detect rank promotion
          if (oldRank >= 0 && newRank > oldRank) {
            setNotification({
              type: "rank",
              oldRank: previous.rank,
              newRank: data.rank,
              oldBounty: previous.total_bounty,
              newBounty: data.total_bounty,
            });
          }

          // Detect level increase without rank promotion
          else if (data.level > previous.level) {
            setNotification({
              type: "level",
              oldLevel: previous.level,
              newLevel: data.level,
              oldBounty: previous.total_bounty,
              newBounty: data.total_bounty,
            });
          }
        }

        // Save latest progress to prevent repeated notifications
        localStorage.setItem(
          storageKey,
          JSON.stringify({
            rank: data.rank,
            level: data.level,
            total_xp: data.total_xp,
            total_bounty: data.total_bounty,
          })
        );

      } catch (err) {
        if (active) {
          setError(err.message);
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    }

    fetchRewards();

    return () => {
      active = false;
    };
  }, []);

  const theme = isArise ? "arise" : "grandline";

  if (loading) {
    return (
      <section className={`character-status ${theme}`}>
        <p>Loading character status...</p>
      </section>
    );
  }

  if (error || !rewards) {
    return (
      <section className={`character-status ${theme}`}>
        <p>{error || "Character status unavailable."}</p>
      </section>
    );
  }

  const progress = Math.min(
    100,
    Math.max(0, rewards.rank_progress)
  );

  function getNotificationTitle() {
    if (!isArise) {
      return "BOUNTY INCREASED!";
    }

    return notification.type === "rank"
      ? "RANK UP!"
      : "LEVEL UP!";
  }

  function getNotificationMessage() {
    if (!isArise) {
      return (
        `Captain! Your bounty has increased from ` +
        `฿${notification.oldBounty.toLocaleString("en-IN")} ` +
        `to ฿${notification.newBounty.toLocaleString("en-IN")}. ` +
        `Your reputation is growing across the Grand Line!`
      );
    }

    if (notification.type === "rank") {
      return (
        `Congratulations, Hunter! You have been promoted ` +
        `from ${notification.oldRank}-Rank ` +
        `to ${notification.newRank}-Rank.`
      );
    }

    return (
      `Congratulations, Hunter! You have advanced ` +
      `from Level ${notification.oldLevel} ` +
      `to Level ${notification.newLevel}.`
    );
  }

  return (
    <>
      <section className={`character-status ${theme}`}>

        <div className="character-status-heading">
          {isArise
            ? "⚔ HUNTER STATUS"
            : "☠ CAPTAIN'S STATUS"}
        </div>

        <div className="character-status-main">

          <img
            src={
              isArise
                ? "/anime/jinwoo.jpeg"
                : "/anime/luffy.png"
            }
            alt={isArise ? "Sung Jinwoo" : "Luffy"}
            className="character-status-image"
          />

          <div className="character-status-info">

            <span className="character-class">
              {isArise
                ? "CAREER HUNTER"
                : "PIRATE CAPTAIN"}
            </span>

            <h2>LEVEL {rewards.level}</h2>

            <h3>
              {isArise
                ? `${rewards.rank}-RANK HUNTER`
                : "WANTED PIRATE"}
            </h3>

          </div>

        </div>

        <div className="character-status-stats">

          <div className="character-stat">

            <span>
              {isArise ? "TOTAL EXP" : "TOTAL BOUNTY"}
            </span>

            <strong>
              {isArise
                ? `${rewards.total_xp.toLocaleString()} XP`
                : `฿${rewards.total_bounty.toLocaleString("en-IN")}`}
            </strong>

          </div>

          <div className="character-stat">
            <span>ACHIEVEMENTS</span>
            <strong>{rewards.achievements}</strong>
          </div>

        </div>

        <div className="character-progress-header">

          <span>
            {isArise
              ? "RANK PROGRESSION"
              : "BOUNTY PROGRESSION"}
          </span>

          <span>{progress}%</span>

        </div>

        <div
          className="character-progress-track"
          role="progressbar"
          aria-label={
            isArise
              ? "Rank progression"
              : "Bounty progression"
          }
          aria-valuenow={progress}
          aria-valuemin={0}
          aria-valuemax={100}
        >
          <div
            className="character-progress-fill"
            style={{ width: `${progress}%` }}
          />
        </div>

        <p className="character-next-rank">

          {rewards.next_rank
            ? isArise
              ? `${rewards.xp_remaining} EXP remaining to ${rewards.next_rank}-Rank`
              : `฿${(rewards.xp_remaining * 100).toLocaleString("en-IN")} to next milestone`
            : isArise
              ? "MAXIMUM RANK ACHIEVED!"
              : "MAXIMUM BOUNTY MILESTONE ACHIEVED!"}

        </p>

        <div className="character-status-footer">
          {isArise
            ? "Keep completing quests. Keep leveling up."
            : "Every mission brings you closer to your dream!"}
        </div>

      </section>

      {/* Rank Up and Level Up Notification */}

      {notification && (
        <SystemNotification
          isArise={isArise}
          title={getNotificationTitle()}
          message={getNotificationMessage()}
          onClose={() => setNotification(null)}
        />
      )}

    </>
  );
}