
    import React from 'react';
    export const BRAND = {
      name:'Field Notes', short:'Notes', repo:'Example project', amber:'#D3923C', ink:'#171714',
      paper:'#F5F3EE', slate:'#B5B0A5', font:'system-ui, sans-serif'
    };
    export const MARK_PATHS={frame:'M10 10H54V54H10Z',cut:'M22 22H42V42H22Z'};
    export const ShotcraftMark: React.FC<{size?:number}> = ({size=96}) => (
      <svg width={size} height={size} viewBox="0 0 64 64"><circle cx="32" cy="32" r="25" fill="#D3923C"/>
        <rect x="23" y="23" width="18" height="18" rx="5" fill="#171714"/></svg>
    );
    export const ShotcraftWordmark: React.FC<{size?:number}> = ({size=48}) => <span style={{fontSize:size}}>Field Notes</span>;
    const sample={motto:'Make each step clear',taglines:['From notes to a complete story','Good ideas in motion',
      'Show the work','Every step on a timeline','Review the scene','Compare results','Find the detail','Record the changes'],
      features:['Prepare','Organize','Compose','Compare','Review','Edit','Render','Share'],
      praise:['Easy to follow','Clear to read','A shorter process','Consistent and legible','The result is ready'],
      works:'A sample motion scene'};
    export const PITCH={en:sample,zh:sample};
