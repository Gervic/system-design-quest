/* eslint-disable */
/**
 * GENERATED FILE - do not edit by hand.
 * Source: packages/contracts/openapi.json (generated from the FastAPI app).
 * Regenerate with `npm run generate:types`; CI fails if this file is out of date.
 */

export interface paths {
    "/": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Root */
        get: operations["root__get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/admin/content/drafts": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Drafts */
        get: operations["drafts_api_v1_admin_content_drafts_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/admin/content/drafts/{draft_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Draft */
        get: operations["draft_api_v1_admin_content_drafts__draft_id__get"];
        /** Update */
        put: operations["update_api_v1_admin_content_drafts__draft_id__put"];
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/admin/content/drafts/{draft_id}/approve": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Approve */
        post: operations["approve_api_v1_admin_content_drafts__draft_id__approve_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/admin/content/drafts/{draft_id}/publish": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Publish */
        post: operations["publish_api_v1_admin_content_drafts__draft_id__publish_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/admin/content/drafts/{draft_id}/reject": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Reject */
        post: operations["reject_api_v1_admin_content_drafts__draft_id__reject_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/admin/content/generate": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Generate
         * @description Always records a draft. Provider failures yield `status: failed` with an `error_code`; the draft is never published.
         */
        post: operations["generate_api_v1_admin_content_generate_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/architectures": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** List */
        get: operations["list__api_v1_architectures_get"];
        put?: never;
        /** Create */
        post: operations["create_api_v1_architectures_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/architectures/{project_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get */
        get: operations["get_api_v1_architectures__project_id__get"];
        /** Save */
        put: operations["save_api_v1_architectures__project_id__put"];
        post?: never;
        /** Delete */
        delete: operations["delete_api_v1_architectures__project_id__delete"];
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/architectures/validate": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Validate */
        post: operations["validate_api_v1_architectures_validate_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/auth/forgot-password": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Forgot Password
         * @description Always answers the same, whether or not the address has an account (no account enumeration).
         */
        post: operations["forgot_password_api_v1_auth_forgot_password_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/auth/login": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Login */
        post: operations["login_api_v1_auth_login_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/auth/logout": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Logout
         * @description Revoke every token issued to this user so far (the next login gets a new version). It signs the user
         *     out of all devices; a stolen token stops working immediately instead of at expiry.
         */
        post: operations["logout_api_v1_auth_logout_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/auth/me": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Me */
        get: operations["me_api_v1_auth_me_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/auth/refresh": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Refresh
         * @description Renew an active session: a new token with a fresh lifetime, same revocation version and same login time.
         *     Only a still-valid token can be renewed (an expired one means signing in again), and never beyond
         *     SESSION_MAX_AGE_HOURS since the original login.
         */
        post: operations["refresh_api_v1_auth_refresh_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/auth/register": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Register */
        post: operations["register_api_v1_auth_register_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/auth/resend-verification": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Resend Verification */
        post: operations["resend_verification_api_v1_auth_resend_verification_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/auth/reset-password": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Reset Password */
        post: operations["reset_password_api_v1_auth_reset_password_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/auth/verify-email": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /**
         * Verify Email
         * @description The token in the e-mailed link is the credential, so this route needs no session.
         */
        post: operations["verify_email_api_v1_auth_verify_email_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/components": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Components */
        get: operations["components_api_v1_components_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/lessons/{lesson_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Lesson */
        get: operations["lesson_api_v1_lessons__lesson_id__get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/lessons/{lesson_id}/complete": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Complete Lesson */
        post: operations["complete_lesson_api_v1_lessons__lesson_id__complete_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/mentor/messages": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Send */
        post: operations["send_api_v1_mentor_messages_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/mentor/sessions/{session_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Session */
        get: operations["session_api_v1_mentor_sessions__session_id__get"];
        put?: never;
        post?: never;
        /** Delete */
        delete: operations["delete_api_v1_mentor_sessions__session_id__delete"];
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/missions": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Missions */
        get: operations["missions_api_v1_missions_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/missions/{mission_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Mission */
        get: operations["mission_api_v1_missions__mission_id__get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/missions/{mission_id}/complete": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Complete */
        post: operations["complete_api_v1_missions__mission_id__complete_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/profile/achievements": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Achievements */
        get: operations["achievements_api_v1_profile_achievements_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/profile/progress": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Progress */
        get: operations["progress_api_v1_profile_progress_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/profile/xp-history": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Xp History */
        get: operations["xp_history_api_v1_profile_xp_history_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/quizzes/{quiz_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Quiz */
        get: operations["quiz_api_v1_quizzes__quiz_id__get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/quizzes/{quiz_id}/attempts": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Attempt */
        post: operations["attempt_api_v1_quizzes__quiz_id__attempts_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/scenarios": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Scenarios */
        get: operations["scenarios_api_v1_scenarios_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/simulations": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Runs */
        get: operations["runs_api_v1_simulations_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/simulations/{run_id}": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Get Run */
        get: operations["get_run_api_v1_simulations__run_id__get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/simulations/run": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        get?: never;
        put?: never;
        /** Run */
        post: operations["run_api_v1_simulations_run_post"];
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/api/v1/tracks": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Tracks */
        get: operations["tracks_api_v1_tracks_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
    "/health": {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        /** Health Check */
        get: operations["health_check_health_get"];
        put?: never;
        post?: never;
        delete?: never;
        options?: never;
        head?: never;
        patch?: never;
        trace?: never;
    };
}
export type webhooks = Record<string, never>;
export interface components {
    schemas: {
        /** AchievementOut */
        AchievementOut: {
            /** Code */
            code: string | null;
            /** Description */
            description: string | null;
            /** Id */
            id: string;
            /** Name */
            name: string;
            /** Unlocked */
            unlocked: boolean;
            /** Unlocked At */
            unlocked_at: string | null;
        };
        /** CalloutBlock */
        app__modules__ai__content__schemas__CalloutBlock: {
            /** Text */
            text: string;
            /**
             * @description discriminator enum property added by openapi-typescript
             * @enum {string}
             */
            type: "callout";
            /**
             * Variant
             * @enum {string}
             */
            variant: "analogy" | "note" | "example";
        };
        /** GlossaryBlock */
        app__modules__ai__content__schemas__GlossaryBlock: {
            /** Definition */
            definition: string;
            /** Term */
            term: string;
            /**
             * @description discriminator enum property added by openapi-typescript
             * @enum {string}
             */
            type: "glossary";
        };
        /** HeadingBlock */
        app__modules__ai__content__schemas__HeadingBlock: {
            /** Text */
            text: string;
            /**
             * @description discriminator enum property added by openapi-typescript
             * @enum {string}
             */
            type: "heading";
        };
        /** ListBlock */
        app__modules__ai__content__schemas__ListBlock: {
            /** Items */
            items: string[];
            /**
             * @description discriminator enum property added by openapi-typescript
             * @enum {string}
             */
            type: "list";
        };
        /** ParagraphBlock */
        app__modules__ai__content__schemas__ParagraphBlock: {
            /** Text */
            text: string;
            /**
             * @description discriminator enum property added by openapi-typescript
             * @enum {string}
             */
            type: "paragraph";
        };
        /** QuizOut */
        app__modules__ai__content__schemas__QuizOut: {
            /** Questions */
            questions: components["schemas"]["QuizQuestionOut"][];
            /** Title */
            title: string;
        };
        /** CalloutBlock */
        app__modules__learning__schemas__CalloutBlock: {
            /** Text */
            text: string;
            /**
             * @description discriminator enum property added by openapi-typescript
             * @enum {string}
             */
            type: "callout";
            /**
             * Variant
             * @enum {string}
             */
            variant: "analogy" | "note" | "example";
        };
        /** GlossaryBlock */
        app__modules__learning__schemas__GlossaryBlock: {
            /** Definition */
            definition: string;
            /** Term */
            term: string;
            /**
             * @description discriminator enum property added by openapi-typescript
             * @enum {string}
             */
            type: "glossary";
        };
        /** HeadingBlock */
        app__modules__learning__schemas__HeadingBlock: {
            /** Text */
            text: string;
            /**
             * @description discriminator enum property added by openapi-typescript
             * @enum {string}
             */
            type: "heading";
        };
        /** ListBlock */
        app__modules__learning__schemas__ListBlock: {
            /** Items */
            items: string[];
            /**
             * @description discriminator enum property added by openapi-typescript
             * @enum {string}
             */
            type: "list";
        };
        /** ParagraphBlock */
        app__modules__learning__schemas__ParagraphBlock: {
            /** Text */
            text: string;
            /**
             * @description discriminator enum property added by openapi-typescript
             * @enum {string}
             */
            type: "paragraph";
        };
        /** QuizOut */
        app__modules__learning__schemas__QuizOut: {
            /** Id */
            id: string;
            /** Lesson Id */
            lesson_id: string;
            /** Questions */
            questions: components["schemas"]["QuestionOut"][];
            /** Title */
            title: string | null;
        };
        /**
         * ApprovedSource
         * @description Curated reference metadata supplied by the editor. The model may cite only these ids.
         */
        ApprovedSource: {
            /** Id */
            id: string;
            /** Title */
            title: string;
            /** Url */
            url?: string | null;
        };
        /** ArchitectureGraph */
        "ArchitectureGraph-Input": {
            /** Edges */
            edges: components["schemas"]["Edge"][];
            /** Nodes */
            nodes: components["schemas"]["Node"][];
            /**
             * Schema Version
             * @constant
             */
            schema_version: "1.0";
        };
        /** ArchitectureGraph */
        "ArchitectureGraph-Output": {
            /** Edges */
            edges: components["schemas"]["Edge"][];
            /** Nodes */
            nodes: components["schemas"]["Node"][];
            /**
             * Schema Version
             * @constant
             */
            schema_version: "1.0";
        };
        /** AttemptIn */
        AttemptIn: {
            /** Answers */
            answers: {
                [key: string]: string;
            };
        };
        /** AttemptOut */
        AttemptOut: {
            /**
             * Completed At
             * Format: date-time
             */
            completed_at: string;
            /** Id */
            id: string;
            /** Passed */
            passed: boolean;
            /** Results */
            results: components["schemas"]["QuestionResult"][];
            /** Score */
            score: number;
            /** Total Xp */
            total_xp: number;
            /** Xp Awarded */
            xp_awarded: number;
        };
        /** Bottleneck */
        Bottleneck: {
            /** Capacity Rps */
            capacity_rps: number | null;
            /** Component Id */
            component_id: string | null;
            /** Component Type */
            component_type: string | null;
            /**
             * Kind
             * @enum {string}
             */
            kind: "overloaded" | "failed" | "near_capacity" | "no_traffic_source";
            /** Loss Cause */
            loss_cause: string | null;
            /** Lost Rps */
            lost_rps: number;
            /** Offered Rps */
            offered_rps: number;
            /** Primary */
            primary: boolean;
            /** Utilization */
            utilization: number | null;
        };
        /** CalloutBlock */
        "CalloutBlock-Input": {
            /** Text */
            text: string;
            /**
             * @description discriminator enum property added by openapi-typescript
             * @enum {string}
             */
            type: "callout";
            /**
             * Variant
             * @enum {string}
             */
            variant: "analogy" | "note" | "example";
        };
        /** ComponentOut */
        ComponentOut: {
            /** Category */
            category: string;
            /** Config */
            config: components["schemas"]["ConfigFieldOut"][];
            /** Connects To */
            connects_to: string[];
            /** Simulated */
            simulated: boolean;
            /** Type */
            type: string;
        };
        /** ComponentResult */
        ComponentResult: {
            /** Capacity Rps */
            capacity_rps: number | null;
            /** Dropped Rps */
            dropped_rps: number;
            /** Id */
            id: string;
            /** Loss Cause */
            loss_cause: string | null;
            /** Offered Rps */
            offered_rps: number;
            /** Processed Rps */
            processed_rps: number;
            /**
             * Status
             * @enum {string}
             */
            status: "healthy" | "saturated" | "overloaded" | "failed" | "idle" | "ignored";
            /** Type */
            type: string;
            /** Utilization */
            utilization: number | null;
        };
        /** ConfigFieldOut */
        ConfigFieldOut: {
            /** Choices */
            choices: string[];
            /** Default */
            default: unknown;
            /**
             * Kind
             * @enum {string}
             */
            kind: "int" | "float" | "enum";
            /** Maximum */
            maximum: number | null;
            /** Minimum */
            minimum: number | null;
            /** Name */
            name: string;
            /** Unit */
            unit: string | null;
        };
        /** DraftOut */
        DraftOut: {
            /** Approved Sources */
            approved_sources: components["schemas"]["ApprovedSource"][];
            /** Attempts */
            attempts: number;
            content: components["schemas"]["GeneratedLesson-Output"] | null;
            /** Content Types */
            content_types: ("text" | "analogy" | "quiz" | "challenge")[];
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
            /** Error Code */
            error_code: string | null;
            /** Id */
            id: string;
            /** Input Tokens */
            input_tokens: number | null;
            /** Issues */
            issues: components["schemas"]["Issue"][];
            /** Language */
            language: string;
            /** Learning Objectives */
            learning_objectives: string[];
            /** Level */
            level: string;
            /** Model */
            model: string | null;
            /** Output Tokens */
            output_tokens: number | null;
            /** Prompt Hash */
            prompt_hash: string;
            /** Prompt Version */
            prompt_version: string;
            /** Provider */
            provider: string;
            /** Published Lesson Id */
            published_lesson_id: string | null;
            /** Raw Output */
            raw_output: string | null;
            /** Reviewed At */
            reviewed_at: string | null;
            /** Schema Version */
            schema_version: string;
            /**
             * Status
             * @enum {string}
             */
            status: "ready_for_review" | "invalid" | "failed" | "approved" | "rejected" | "published";
            /** Title */
            title: string | null;
            /** Topic */
            topic: string;
        };
        /** DraftSummary */
        DraftSummary: {
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
            /** Error Code */
            error_code: string | null;
            /** Id */
            id: string;
            /** Language */
            language: string;
            /** Level */
            level: string;
            /** Model */
            model: string | null;
            /** Provider */
            provider: string;
            /**
             * Status
             * @enum {string}
             */
            status: "ready_for_review" | "invalid" | "failed" | "approved" | "rejected" | "published";
            /** Title */
            title: string | null;
            /** Topic */
            topic: string;
        };
        /** Edge */
        Edge: {
            /** Id */
            id: string;
            /** Source */
            source: string;
            /** Target */
            target: string;
        };
        /** ForgotPasswordRequest */
        ForgotPasswordRequest: {
            /**
             * Email
             * Format: email
             */
            email: string;
        };
        /** GeneratedLesson */
        "GeneratedLesson-Input": {
            /** Blocks */
            blocks: (components["schemas"]["HeadingBlock-Input"] | components["schemas"]["ParagraphBlock-Input"] | components["schemas"]["ListBlock-Input"] | components["schemas"]["CalloutBlock-Input"] | components["schemas"]["GlossaryBlock-Input"])[];
            /** Learning Objectives */
            learning_objectives: string[];
            quiz: components["schemas"]["QuizOut-Input"];
            /** References */
            references?: string[];
            /** Title */
            title: string;
        };
        /** GeneratedLesson */
        "GeneratedLesson-Output": {
            /** Blocks */
            blocks: (components["schemas"]["app__modules__ai__content__schemas__HeadingBlock"] | components["schemas"]["app__modules__ai__content__schemas__ParagraphBlock"] | components["schemas"]["app__modules__ai__content__schemas__ListBlock"] | components["schemas"]["app__modules__ai__content__schemas__CalloutBlock"] | components["schemas"]["app__modules__ai__content__schemas__GlossaryBlock"])[];
            /** Learning Objectives */
            learning_objectives: string[];
            quiz: components["schemas"]["app__modules__ai__content__schemas__QuizOut"];
            /** References */
            references: string[];
            /** Title */
            title: string;
        };
        /** GenerationInput */
        GenerationInput: {
            /** Approved Sources */
            approved_sources?: components["schemas"]["ApprovedSource"][];
            /** Content Types */
            content_types?: ("text" | "analogy" | "quiz" | "challenge")[];
            /**
             * Language
             * @enum {string}
             */
            language: "en" | "pt-BR";
            /** Learning Objectives */
            learning_objectives: string[];
            /**
             * Level
             * @enum {string}
             */
            level: "beginner" | "intermediate" | "advanced";
            /** Topic */
            topic: string;
        };
        /** GlossaryBlock */
        "GlossaryBlock-Input": {
            /** Definition */
            definition: string;
            /** Term */
            term: string;
            /**
             * @description discriminator enum property added by openapi-typescript
             * @enum {string}
             */
            type: "glossary";
        };
        /** HeadingBlock */
        "HeadingBlock-Input": {
            /** Text */
            text: string;
            /**
             * @description discriminator enum property added by openapi-typescript
             * @enum {string}
             */
            type: "heading";
        };
        /** HistoryMessage */
        HistoryMessage: {
            /** Content */
            content: string;
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
            /**
             * Role
             * @enum {string}
             */
            role: "user" | "mentor";
        };
        /** HTTPValidationError */
        HTTPValidationError: {
            /** Detail */
            detail?: components["schemas"]["ValidationError"][];
        };
        /** Issue */
        Issue: {
            /** Code */
            code: string;
            /** Path */
            path: string | null;
            /**
             * Severity
             * @enum {string}
             */
            severity: "error" | "warning";
        };
        /** IssueOut */
        IssueOut: {
            /** Code */
            code: string;
            /** Edge Id */
            edge_id: string | null;
            /** Node Id */
            node_id: string | null;
            /** Params */
            params: Record<string, never>;
            /**
             * Severity
             * @enum {string}
             */
            severity: "error" | "warning";
        };
        /** LessonCompleteOut */
        LessonCompleteOut: {
            /**
             * Status
             * @constant
             */
            status: "completed";
            /** Total Xp */
            total_xp: number;
            /** Xp Awarded */
            xp_awarded: number;
        };
        /** LessonContent */
        LessonContent: {
            /** Blocks */
            blocks: (components["schemas"]["app__modules__learning__schemas__HeadingBlock"] | components["schemas"]["app__modules__learning__schemas__ParagraphBlock"] | components["schemas"]["app__modules__learning__schemas__ListBlock"] | components["schemas"]["app__modules__learning__schemas__CalloutBlock"] | components["schemas"]["app__modules__learning__schemas__GlossaryBlock"])[];
            /**
             * Learning Objectives
             * @default []
             */
            learning_objectives: string[];
            /**
             * Schema Version
             * @constant
             */
            schema_version: 1;
        };
        /** LessonOut */
        LessonOut: {
            content: components["schemas"]["LessonContent"];
            /** Id */
            id: string;
            /** Language */
            language: string;
            quiz: components["schemas"]["QuizSummary"] | null;
            /** Slug */
            slug: string;
            /**
             * Status
             * @enum {string}
             */
            status: "not_started" | "in_progress" | "completed";
            /** Title */
            title: string;
        };
        /** LessonSummary */
        LessonSummary: {
            /** Id */
            id: string;
            /** Slug */
            slug: string;
            /**
             * Status
             * @enum {string}
             */
            status: "not_started" | "in_progress" | "completed";
            /** Title */
            title: string;
        };
        /** ListBlock */
        "ListBlock-Input": {
            /** Items */
            items: string[];
            /**
             * @description discriminator enum property added by openapi-typescript
             * @enum {string}
             */
            type: "list";
        };
        /** MeResponse */
        MeResponse: {
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
            /** Email */
            email: string;
            /**
             * Email Verified
             * @default false
             */
            email_verified: boolean;
            /** Id */
            id: string;
            /** Is Active */
            is_active: boolean;
            /**
             * Is Admin
             * @default false
             */
            is_admin: boolean;
            profile: components["schemas"]["ProfileResponse"] | null;
        };
        /** MessageIn */
        MessageIn: {
            /** Architecture Id */
            architecture_id?: string | null;
            /** Language */
            language?: ("en" | "pt-BR") | null;
            /** Message */
            message: string;
            /** Mission Id */
            mission_id?: string | null;
            /** Session Id */
            session_id?: string | null;
        };
        /** MessageOut */
        MessageOut: {
            reply: components["schemas"]["ReplyOut"];
            /** Session Id */
            session_id: string;
        };
        /** Metrics */
        Metrics: {
            /** Cache Hit Fraction */
            cache_hit_fraction: number;
            /** Database Queries Per Second */
            database_queries_per_second: number;
            /** Failed Rps */
            failed_rps: number;
            /** Offered Rps */
            offered_rps: number;
            /** Success Rate */
            success_rate: number;
            /** Successful Rps */
            successful_rps: number;
        };
        /** MissionCheckOut */
        MissionCheckOut: {
            /** Met */
            met: boolean;
            /** Rule */
            rule: string;
        };
        /** MissionCompleteOut */
        MissionCompleteOut: {
            /** New Achievements */
            new_achievements: string[];
            /**
             * Status
             * @constant
             */
            status: "completed";
            /** Total Xp */
            total_xp: number;
            /** Xp Awarded */
            xp_awarded: number;
        };
        /** MissionOut */
        MissionOut: {
            /** Description */
            description: string | null;
            /** Id */
            id: string;
            /** Order */
            order: number;
            /** Requirements */
            requirements: components["schemas"]["RequirementOut"][];
            /** Scenario */
            scenario: string | null;
            /** Slug */
            slug: string;
            /**
             * Status
             * @enum {string}
             */
            status: "completed" | "available" | "locked" | "coming_soon";
            /** Title */
            title: string;
            /** Xp Reward */
            xp_reward: number;
        };
        /** ModuleOut */
        ModuleOut: {
            /** Description */
            description: string | null;
            /** Id */
            id: string;
            /** Lessons */
            lessons: components["schemas"]["LessonSummary"][];
            /** Name */
            name: string;
            /** Slug */
            slug: string;
        };
        /** Node */
        Node: {
            /** Config */
            config?: {
                [key: string]: boolean | number | string;
            };
            /** Id */
            id: string;
            position: components["schemas"]["Position"];
            /** Type */
            type: string;
        };
        /** ParagraphBlock */
        "ParagraphBlock-Input": {
            /** Text */
            text: string;
            /**
             * @description discriminator enum property added by openapi-typescript
             * @enum {string}
             */
            type: "paragraph";
        };
        /** Position */
        Position: {
            /** X */
            x: number;
            /** Y */
            y: number;
        };
        /** ProfileResponse */
        ProfileResponse: {
            /** Current Career Level */
            current_career_level: string;
            /** Display Name */
            display_name: string | null;
            /** Id */
            id: string;
            /** Language */
            language: string;
            /** Total Xp */
            total_xp: number;
            /** Username */
            username: string;
        };
        /** ProgressOut */
        ProgressOut: {
            /** Completed Lesson Ids */
            completed_lesson_ids: string[];
            /** Current Career Level */
            current_career_level: string;
            /** Lessons Completed */
            lessons_completed: number;
            /** Lessons Total */
            lessons_total: number;
            /** Level */
            level: number;
            /** Next Career Level */
            next_career_level: string | null;
            /** Passed Quiz Ids */
            passed_quiz_ids: string[];
            /** Total Xp */
            total_xp: number;
            /** Xp Into Level */
            xp_into_level: number;
            /** Xp Per Level */
            xp_per_level: number;
            /** Xp To Next Career Level */
            xp_to_next_career_level: number | null;
        };
        /** ProjectCreate */
        ProjectCreate: {
            architecture?: components["schemas"]["ArchitectureGraph-Input"] | null;
            /** Description */
            description?: string | null;
            /** Mission Id */
            mission_id?: string | null;
            /** Title */
            title: string;
        };
        /** ProjectOut */
        ProjectOut: {
            architecture: components["schemas"]["ArchitectureGraph-Output"];
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
            /** Description */
            description: string | null;
            /** Id */
            id: string;
            /** Issues */
            issues: components["schemas"]["IssueOut"][];
            /** Mission Checks */
            mission_checks: components["schemas"]["MissionCheckOut"][];
            /** Mission Id */
            mission_id: string | null;
            /** Title */
            title: string;
            /**
             * Updated At
             * Format: date-time
             */
            updated_at: string;
            /** Version Number */
            version_number: number;
        };
        /** ProjectSummary */
        ProjectSummary: {
            /** Description */
            description: string | null;
            /** Id */
            id: string;
            /** Mission Id */
            mission_id: string | null;
            /** Title */
            title: string;
            /**
             * Updated At
             * Format: date-time
             */
            updated_at: string;
            /** Version Number */
            version_number: number;
        };
        /** ProjectUpdate */
        ProjectUpdate: {
            architecture: components["schemas"]["ArchitectureGraph-Input"];
            /** Description */
            description?: string | null;
            /** Title */
            title?: string | null;
        };
        /** PublishOut */
        PublishOut: {
            /** Lesson Id */
            lesson_id: string;
            /**
             * Status
             * @constant
             */
            status: "published";
        };
        /** PublishRequest */
        PublishRequest: {
            /** Lesson Slug */
            lesson_slug: string;
            /** Module Slug */
            module_slug: string;
            /** Order */
            order?: number | null;
        };
        /**
         * QuestionOut
         * @description A question as shown to the learner. Never includes the answer key.
         */
        QuestionOut: {
            /** Id */
            id: string;
            /** Options */
            options: string[];
            /** Text */
            text: string;
            /** Type */
            type: string;
        };
        /** QuestionResult */
        QuestionResult: {
            /** Correct */
            correct: boolean;
            /** Correct Option */
            correct_option: number;
            /** Explanation */
            explanation: string | null;
            /** Question Id */
            question_id: string;
        };
        /** QuizOut */
        "QuizOut-Input": {
            /** Questions */
            questions: components["schemas"]["QuizQuestionOut"][];
            /** Title */
            title: string;
        };
        /** QuizQuestionOut */
        QuizQuestionOut: {
            /** Correct Index */
            correct_index: number;
            /** Explanation */
            explanation: string;
            /** Options */
            options: string[];
            /** Text */
            text: string;
            /**
             * Type
             * @enum {string}
             */
            type: "multiple_choice" | "true_false";
        };
        /** QuizSummary */
        QuizSummary: {
            /** Id */
            id: string;
            /** Title */
            title: string | null;
        };
        /** Recommendation */
        Recommendation: {
            /** Code */
            code: string;
            /** Params */
            params: {
                [key: string]: string | number | string[];
            };
        };
        /**
         * RegisterAccepted
         * @description Same answer whether the account was created or the e-mail already existed (no account enumeration).
         */
        RegisterAccepted: {
            /**
             * Status
             * @default accepted
             * @constant
             */
            status: "accepted";
        };
        /** RegisterRequest */
        RegisterRequest: {
            /** Display Name */
            display_name?: string | null;
            /**
             * Email
             * Format: email
             */
            email: string;
            /**
             * Initial Knowledge Level
             * @default beginner
             * @enum {string}
             */
            initial_knowledge_level: "beginner" | "intermediate" | "advanced";
            /**
             * Language
             * @default en
             * @enum {string}
             */
            language: "en" | "pt-BR";
            /** Password */
            password: string;
            /** Username */
            username: string;
        };
        /** ReplyOut */
        ReplyOut: {
            /** Focus */
            focus: string;
            /** Grounded On */
            grounded_on: string[];
            /** Hint Level */
            hint_level: number;
            /**
             * Is Evaluation
             * @default false
             * @constant
             */
            is_evaluation: false;
            /**
             * Kind
             * @enum {string}
             */
            kind: "socratic" | "hint" | "boundary" | "fallback";
            /** Questions */
            questions: string[];
            /**
             * Source
             * @enum {string}
             */
            source: "rule_based" | "llm";
            /** Text */
            text: string;
        };
        /**
         * RequirementOut
         * @description A mission requirement and whether the current user meets it.
         */
        RequirementOut: {
            /**
             * Kind
             * @enum {string}
             */
            kind: "unlock" | "completion";
            /** Met */
            met: boolean;
            /** Type */
            type: string;
            /** Value */
            value: string;
        };
        /** ResetPasswordRequest */
        ResetPasswordRequest: {
            /** New Password */
            new_password: string;
            /** Token */
            token: string;
        };
        /** RunOut */
        RunOut: {
            /** Architecture Id */
            architecture_id: string;
            /** Architecture Version Number */
            architecture_version_number: number | null;
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
            /** Engine Version */
            engine_version: string;
            /** Execution Time Ms */
            execution_time_ms: number;
            /** Id */
            id: string;
            /** Input Hash */
            input_hash: string;
            /**
             * Outcome
             * @enum {string}
             */
            outcome: "healthy" | "degraded" | "failing";
            result: components["schemas"]["SimulationResult"];
            scenario: components["schemas"]["ScenarioUsed"];
            /** Success Rate */
            success_rate: number;
        };
        /** RunRequest */
        RunRequest: {
            /** Architecture Id */
            architecture_id: string;
            /** Requests Per Second */
            requests_per_second?: number | null;
            /** Scenario Slug */
            scenario_slug: string;
        };
        /** RunSummary */
        RunSummary: {
            /** Architecture Id */
            architecture_id: string;
            /** Architecture Version Number */
            architecture_version_number: number | null;
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
            /** Id */
            id: string;
            /**
             * Outcome
             * @enum {string}
             */
            outcome: "healthy" | "degraded" | "failing";
            scenario: components["schemas"]["ScenarioUsed"];
            /** Success Rate */
            success_rate: number;
        };
        /** ScenarioOut */
        ScenarioOut: {
            /** Description */
            description: string | null;
            /** Failure Count */
            failure_count: number;
            /** Id */
            id: string;
            /** Name */
            name: string;
            /** Requests Per Second */
            requests_per_second: number;
            /** Slug */
            slug: string;
            /** Version */
            version: number;
        };
        /** ScenarioUsed */
        ScenarioUsed: {
            /** Failed Components */
            failed_components: string[];
            /** Requests Per Second */
            requests_per_second: number;
            /** Slug */
            slug: string;
            /** Version */
            version: number;
        };
        /** SessionOut */
        SessionOut: {
            /** Architecture Id */
            architecture_id: string | null;
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
            /** Id */
            id: string;
            /** Messages */
            messages: components["schemas"]["HistoryMessage"][];
            /** Mission Id */
            mission_id: string | null;
        };
        /** SimulationResult */
        SimulationResult: {
            /** Assumptions */
            assumptions: string[];
            /** Bottlenecks */
            bottlenecks: components["schemas"]["Bottleneck"][];
            /** Components */
            components: components["schemas"]["ComponentResult"][];
            /** Engine Version */
            engine_version: string;
            /** Failed Components */
            failed_components: string[];
            /** Ignored Components */
            ignored_components: string[];
            metrics: components["schemas"]["Metrics"];
            /**
             * Outcome
             * @enum {string}
             */
            outcome: "healthy" | "degraded" | "failing";
            /** Recommendations */
            recommendations: components["schemas"]["Recommendation"][];
        };
        /** Token */
        Token: {
            /** Access Token */
            access_token: string;
            /**
             * Token Type
             * @default bearer
             */
            token_type: string;
        };
        /**
         * TokenSubmit
         * @description A token from an e-mailed link (e-mail verification).
         */
        TokenSubmit: {
            /** Token */
            token: string;
        };
        /** TrackOut */
        TrackOut: {
            /** Description */
            description: string | null;
            /** Id */
            id: string;
            /** Modules */
            modules: components["schemas"]["ModuleOut"][];
            /** Name */
            name: string;
            /** Slug */
            slug: string;
        };
        /** UpdateDraft */
        UpdateDraft: {
            content: components["schemas"]["GeneratedLesson-Input"];
        };
        /** UserLogin */
        UserLogin: {
            /**
             * Email
             * Format: email
             */
            email: string;
            /** Password */
            password: string;
        };
        /** ValidateRequest */
        ValidateRequest: {
            architecture: components["schemas"]["ArchitectureGraph-Input"];
            /** Mission Id */
            mission_id?: string | null;
        };
        /** ValidationError */
        ValidationError: {
            /** Location */
            loc: (string | number)[];
            /** Message */
            msg: string;
            /** Error Type */
            type: string;
        };
        /** ValidationOut */
        ValidationOut: {
            /** Issues */
            issues: components["schemas"]["IssueOut"][];
            /** Mission Checks */
            mission_checks: components["schemas"]["MissionCheckOut"][];
            /** Valid */
            valid: boolean;
        };
        /** XPEventOut */
        XPEventOut: {
            /**
             * Created At
             * Format: date-time
             */
            created_at: string;
            /** Description */
            description: string | null;
            /** Event Type */
            event_type: string;
            /** Id */
            id: string;
            /** Xp Amount */
            xp_amount: number;
        };
    };
    responses: never;
    parameters: never;
    requestBodies: never;
    headers: never;
    pathItems: never;
}
export type $defs = Record<string, never>;
export interface operations {
    root__get: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": unknown;
                };
            };
        };
    };
    drafts_api_v1_admin_content_drafts_get: {
        parameters: {
            query?: {
                limit?: number;
                offset?: number;
                status?: string | null;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["DraftSummary"][];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    draft_api_v1_admin_content_drafts__draft_id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                draft_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["DraftOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    update_api_v1_admin_content_drafts__draft_id__put: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                draft_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UpdateDraft"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["DraftOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    approve_api_v1_admin_content_drafts__draft_id__approve_post: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                draft_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["DraftOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    publish_api_v1_admin_content_drafts__draft_id__publish_post: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                draft_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["PublishRequest"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["PublishOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    reject_api_v1_admin_content_drafts__draft_id__reject_post: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                draft_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["DraftOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    generate_api_v1_admin_content_generate_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["GenerationInput"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["DraftOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    list__api_v1_architectures_get: {
        parameters: {
            query?: {
                limit?: number;
                offset?: number;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ProjectSummary"][];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    create_api_v1_architectures_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ProjectCreate"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ProjectOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_api_v1_architectures__project_id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                project_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ProjectOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    save_api_v1_architectures__project_id__put: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                project_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ProjectUpdate"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ProjectOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    delete_api_v1_architectures__project_id__delete: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                project_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    validate_api_v1_architectures_validate_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ValidateRequest"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ValidationOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    forgot_password_api_v1_auth_forgot_password_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ForgotPasswordRequest"];
            };
        };
        responses: {
            /** @description Successful Response */
            202: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RegisterAccepted"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    login_api_v1_auth_login_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["UserLogin"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["Token"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    logout_api_v1_auth_logout_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
        };
    };
    me_api_v1_auth_me_get: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["MeResponse"];
                };
            };
        };
    };
    refresh_api_v1_auth_refresh_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["Token"];
                };
            };
        };
    };
    register_api_v1_auth_register_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["RegisterRequest"];
            };
        };
        responses: {
            /** @description Successful Response */
            202: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RegisterAccepted"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    resend_verification_api_v1_auth_resend_verification_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            202: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RegisterAccepted"];
                };
            };
        };
    };
    reset_password_api_v1_auth_reset_password_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["ResetPasswordRequest"];
            };
        };
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    verify_email_api_v1_auth_verify_email_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["TokenSubmit"];
            };
        };
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    components_api_v1_components_get: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ComponentOut"][];
                };
            };
        };
    };
    lesson_api_v1_lessons__lesson_id__get: {
        parameters: {
            query?: never;
            header?: {
                "accept-language"?: string | null;
            };
            path: {
                lesson_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["LessonOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    complete_lesson_api_v1_lessons__lesson_id__complete_post: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                lesson_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["LessonCompleteOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    send_api_v1_mentor_messages_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["MessageIn"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["MessageOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    session_api_v1_mentor_sessions__session_id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                session_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["SessionOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    delete_api_v1_mentor_sessions__session_id__delete: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                session_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            204: {
                headers: {
                    [name: string]: unknown;
                };
                content?: never;
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    missions_api_v1_missions_get: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["MissionOut"][];
                };
            };
        };
    };
    mission_api_v1_missions__mission_id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                mission_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["MissionOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    complete_api_v1_missions__mission_id__complete_post: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                mission_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["MissionCompleteOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    achievements_api_v1_profile_achievements_get: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AchievementOut"][];
                };
            };
        };
    };
    progress_api_v1_profile_progress_get: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ProgressOut"];
                };
            };
        };
    };
    xp_history_api_v1_profile_xp_history_get: {
        parameters: {
            query?: {
                limit?: number;
                offset?: number;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["XPEventOut"][];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    quiz_api_v1_quizzes__quiz_id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                quiz_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["app__modules__learning__schemas__QuizOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    attempt_api_v1_quizzes__quiz_id__attempts_post: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                quiz_id: string;
            };
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["AttemptIn"];
            };
        };
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["AttemptOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    scenarios_api_v1_scenarios_get: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["ScenarioOut"][];
                };
            };
        };
    };
    runs_api_v1_simulations_get: {
        parameters: {
            query: {
                architecture_id: string;
                limit?: number;
                offset?: number;
            };
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RunSummary"][];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    get_run_api_v1_simulations__run_id__get: {
        parameters: {
            query?: never;
            header?: never;
            path: {
                run_id: string;
            };
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RunOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    run_api_v1_simulations_run_post: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody: {
            content: {
                "application/json": components["schemas"]["RunRequest"];
            };
        };
        responses: {
            /** @description Successful Response */
            201: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["RunOut"];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    tracks_api_v1_tracks_get: {
        parameters: {
            query?: never;
            header?: {
                "accept-language"?: string | null;
            };
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["TrackOut"][];
                };
            };
            /** @description Validation Error */
            422: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": components["schemas"]["HTTPValidationError"];
                };
            };
        };
    };
    health_check_health_get: {
        parameters: {
            query?: never;
            header?: never;
            path?: never;
            cookie?: never;
        };
        requestBody?: never;
        responses: {
            /** @description Successful Response */
            200: {
                headers: {
                    [name: string]: unknown;
                };
                content: {
                    "application/json": unknown;
                };
            };
        };
    };
}
