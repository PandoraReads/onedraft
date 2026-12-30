(()=>{var Xr=Object.create;var fe=Object.defineProperty;var Yr=Object.getOwnPropertyDescriptor;var Jr=Object.getOwnPropertyNames;var Zr=Object.getPrototypeOf,Kr=Object.prototype.hasOwnProperty;var _e=(e,t)=>()=>(e&&(t=e(e=0)),t);var Qr=(e,t)=>()=>(t||e((t={exports:{}}).exports,t),t.exports),lt=(e,t)=>{for(var r in t)fe(e,r,{get:t[r],enumerable:!0})},ut=(e,t,r,o)=>{if(t&&typeof t=="object"||typeof t=="function")for(let n of Jr(t))!Kr.call(e,n)&&n!==r&&fe(e,n,{get:()=>t[n],enumerable:!(o=Yr(t,n))||o.enumerable});return e};var ct=(e,t,r)=>(r=e!=null?Xr(Zr(e)):{},ut(t||!e||!e.__esModule?fe(r,"default",{value:e,enumerable:!0}):r,e)),ft=e=>ut(fe({},"__esModule",{value:!0}),e);function U(e,t){for(var r in t)e[r]=t[r];return e}function Be(e){e&&e.parentNode&&e.parentNode.removeChild(e)}function w(e,t,r){var o,n,i,s={};for(i in t)i=="key"?o=t[i]:i=="ref"?n=t[i]:s[i]=t[i];if(arguments.length>2&&(s.children=arguments.length>3?ne.call(arguments,2):r),typeof e=="function"&&e.defaultProps!=null)for(i in e.defaultProps)s[i]===void 0&&(s[i]=e.defaultProps[i]);return re(e,s,o,n,null)}function re(e,t,r,o,n){var i={type:e,props:t,key:r,ref:o,__k:null,__:null,__b:0,__e:null,__c:null,constructor:void 0,__v:n??++ht,__i:-1,__u:0};return n==null&&m.vnode!=null&&m.vnode(i),i}function he(){return{current:null}}function R(e){return e.children}function E(e,t){this.props=e,this.context=t}function $(e,t){if(t==null)return e.__?$(e.__,e.__i+1):null;for(var r;t<e.__k.length;t++)if((r=e.__k[t])!=null&&r.__e!=null)return r.__e;return typeof e.type=="function"?$(e):null}function yt(e){var t,r;if((e=e.__)!=null&&e.__c!=null){for(e.__e=e.__c.base=null,t=0;t<e.__k.length;t++)if((r=e.__k[t])!=null&&r.__e!=null){e.__e=e.__c.base=r.__e;break}return yt(e)}}function Ue(e){(!e.__d&&(e.__d=!0)&&V.push(e)&&!me.__r++||_t!=m.debounceRendering)&&((_t=m.debounceRendering)||dt)(me)}function me(){for(var e,t,r,o,n,i,s,a=1;V.length;)V.length>a&&V.sort(vt),e=V.shift(),a=V.length,e.__d&&(r=void 0,o=void 0,n=(o=(t=e).__v).__e,i=[],s=[],t.__P&&((r=U({},o)).__v=o.__v+1,m.vnode&&m.vnode(r),ke(t.__P,r,o,t.__n,t.__P.namespaceURI,32&o.__u?[n]:null,i,n??$(o),!!(32&o.__u),s),r.__v=o.__v,r.__.__k[r.__i]=r,Rt(i,r,s),o.__e=o.__=null,r.__e!=n&&yt(r)));me.__r=0}function St(e,t,r,o,n,i,s,a,c,u,f){var l,p,_,h,y,v,d,g=o&&o.__k||bt,P=t.length;for(c=ro(r,t,g,c,P),l=0;l<P;l++)(_=r.__k[l])!=null&&(p=_.__i==-1?oe:g[_.__i]||oe,_.__i=l,v=ke(e,_,p,n,i,s,a,c,u,f),h=_.__e,_.ref&&p.ref!=_.ref&&(p.ref&&Oe(p.ref,null,_),f.push(_.ref,_.__c||h,_)),y==null&&h!=null&&(y=h),(d=!!(4&_.__u))||p.__k===_.__k?c=wt(_,c,e,d):typeof _.type=="function"&&v!==void 0?c=v:h&&(c=h.nextSibling),_.__u&=-7);return r.__e=y,c}function ro(e,t,r,o,n){var i,s,a,c,u,f=r.length,l=f,p=0;for(e.__k=new Array(n),i=0;i<n;i++)(s=t[i])!=null&&typeof s!="boolean"&&typeof s!="function"?(typeof s=="string"||typeof s=="number"||typeof s=="bigint"||s.constructor==String?s=e.__k[i]=re(null,s,null,null,null):ie(s)?s=e.__k[i]=re(R,{children:s},null,null,null):s.constructor===void 0&&s.__b>0?s=e.__k[i]=re(s.type,s.props,s.key,s.ref?s.ref:null,s.__v):e.__k[i]=s,c=i+p,s.__=e,s.__b=e.__b+1,a=null,(u=s.__i=oo(s,r,c,l))!=-1&&(l--,(a=r[u])&&(a.__u|=2)),a==null||a.__v==null?(u==-1&&(n>f?p--:n<f&&p++),typeof s.type!="function"&&(s.__u|=4)):u!=c&&(u==c-1?p--:u==c+1?p++:(u>c?p--:p++,s.__u|=4))):e.__k[i]=null;if(l)for(i=0;i<f;i++)(a=r[i])!=null&&(2&a.__u)==0&&(a.__e==o&&(o=$(a)),Et(a,a));return o}function wt(e,t,r,o){var n,i;if(typeof e.type=="function"){for(n=e.__k,i=0;n&&i<n.length;i++)n[i]&&(n[i].__=e,t=wt(n[i],t,r,o));return t}e.__e!=t&&(o&&(t&&e.type&&!t.parentNode&&(t=$(e)),r.insertBefore(e.__e,t||null)),t=e.__e);do t=t&&t.nextSibling;while(t!=null&&t.nodeType==8);return t}function F(e,t){return t=t||[],e==null||typeof e=="boolean"||(ie(e)?e.some(function(r){F(r,t)}):t.push(e)),t}function oo(e,t,r,o){var n,i,s,a=e.key,c=e.type,u=t[r],f=u!=null&&(2&u.__u)==0;if(u===null&&a==null||f&&a==u.key&&c==u.type)return r;if(o>(f?1:0)){for(n=r-1,i=r+1;n>=0||i<t.length;)if((u=t[s=n>=0?n--:i++])!=null&&(2&u.__u)==0&&a==u.key&&c==u.type)return s}return-1}function pt(e,t,r){t[0]=="-"?e.setProperty(t,r??""):e[t]=r==null?"":typeof r!="number"||to.test(t)?r:r+"px"}function pe(e,t,r,o,n){var i,s;e:if(t=="style")if(typeof r=="string")e.style.cssText=r;else{if(typeof o=="string"&&(e.style.cssText=o=""),o)for(t in o)r&&t in r||pt(e.style,t,"");if(r)for(t in r)o&&r[t]==o[t]||pt(e.style,t,r[t])}else if(t[0]=="o"&&t[1]=="n")i=t!=(t=t.replace(gt,"$1")),s=t.toLowerCase(),t=s in e||t=="onFocusOut"||t=="onFocusIn"?s.slice(2):t.slice(2),e.l||(e.l={}),e.l[t+i]=r,r?o?r.u=o.u:(r.u=Te,e.addEventListener(t,i?Me:Ae,i)):e.removeEventListener(t,i?Me:Ae,i);else{if(n=="http://www.w3.org/2000/svg")t=t.replace(/xlink(H|:h)/,"h").replace(/sName$/,"s");else if(t!="width"&&t!="height"&&t!="href"&&t!="list"&&t!="form"&&t!="tabIndex"&&t!="download"&&t!="rowSpan"&&t!="colSpan"&&t!="role"&&t!="popover"&&t in e)try{e[t]=r??"";break e}catch{}typeof r=="function"||(r==null||r===!1&&t[4]!="-"?e.removeAttribute(t):e.setAttribute(t,t=="popover"&&r==1?"":r))}}function mt(e){return function(t){if(this.l){var r=this.l[t.type+e];if(t.t==null)t.t=Te++;else if(t.t<r.u)return;return r(m.event?m.event(t):t)}}}function ke(e,t,r,o,n,i,s,a,c,u){var f,l,p,_,h,y,v,d,g,P,C,O,D,at,ce,te,Pe,M=t.type;if(t.constructor!==void 0)return null;128&r.__u&&(c=!!(32&r.__u),i=[a=t.__e=r.__e]),(f=m.__b)&&f(t);e:if(typeof M=="function")try{if(d=t.props,g="prototype"in M&&M.prototype.render,P=(f=M.contextType)&&o[f.__c],C=f?P?P.props.value:f.__:o,r.__c?v=(l=t.__c=r.__c).__=l.__E:(g?t.__c=l=new M(d,C):(t.__c=l=new E(d,C),l.constructor=M,l.render=io),P&&P.sub(l),l.state||(l.state={}),l.__n=o,p=l.__d=!0,l.__h=[],l._sb=[]),g&&l.__s==null&&(l.__s=l.state),g&&M.getDerivedStateFromProps!=null&&(l.__s==l.state&&(l.__s=U({},l.__s)),U(l.__s,M.getDerivedStateFromProps(d,l.__s))),_=l.props,h=l.state,l.__v=t,p)g&&M.getDerivedStateFromProps==null&&l.componentWillMount!=null&&l.componentWillMount(),g&&l.componentDidMount!=null&&l.__h.push(l.componentDidMount);else{if(g&&M.getDerivedStateFromProps==null&&d!==_&&l.componentWillReceiveProps!=null&&l.componentWillReceiveProps(d,C),t.__v==r.__v||!l.__e&&l.shouldComponentUpdate!=null&&l.shouldComponentUpdate(d,l.__s,C)===!1){for(t.__v!=r.__v&&(l.props=d,l.state=l.__s,l.__d=!1),t.__e=r.__e,t.__k=r.__k,t.__k.some(function(q){q&&(q.__=t)}),O=0;O<l._sb.length;O++)l.__h.push(l._sb[O]);l._sb=[],l.__h.length&&s.push(l);break e}l.componentWillUpdate!=null&&l.componentWillUpdate(d,l.__s,C),g&&l.componentDidUpdate!=null&&l.__h.push(function(){l.componentDidUpdate(_,h,y)})}if(l.context=C,l.props=d,l.__P=e,l.__e=!1,D=m.__r,at=0,g){for(l.state=l.__s,l.__d=!1,D&&D(t),f=l.render(l.props,l.state,l.context),ce=0;ce<l._sb.length;ce++)l.__h.push(l._sb[ce]);l._sb=[]}else do l.__d=!1,D&&D(t),f=l.render(l.props,l.state,l.context),l.state=l.__s;while(l.__d&&++at<25);l.state=l.__s,l.getChildContext!=null&&(o=U(U({},o),l.getChildContext())),g&&!p&&l.getSnapshotBeforeUpdate!=null&&(y=l.getSnapshotBeforeUpdate(_,h)),te=f,f!=null&&f.type===R&&f.key==null&&(te=Ct(f.props.children)),a=St(e,ie(te)?te:[te],t,r,o,n,i,s,a,c,u),l.base=t.__e,t.__u&=-161,l.__h.length&&s.push(l),v&&(l.__E=l.__=null)}catch(q){if(t.__v=null,c||i!=null)if(q.then){for(t.__u|=c?160:128;a&&a.nodeType==8&&a.nextSibling;)a=a.nextSibling;i[i.indexOf(a)]=null,t.__e=a}else{for(Pe=i.length;Pe--;)Be(i[Pe]);Fe(t)}else t.__e=r.__e,t.__k=r.__k,q.then||Fe(t);m.__e(q,t,r)}else i==null&&t.__v==r.__v?(t.__k=r.__k,t.__e=r.__e):a=t.__e=no(r.__e,t,r,o,n,i,s,c,u);return(f=m.diffed)&&f(t),128&t.__u?void 0:a}function Fe(e){e&&e.__c&&(e.__c.__e=!0),e&&e.__k&&e.__k.forEach(Fe)}function Rt(e,t,r){for(var o=0;o<r.length;o++)Oe(r[o],r[++o],r[++o]);m.__c&&m.__c(t,e),e.some(function(n){try{e=n.__h,n.__h=[],e.some(function(i){i.call(n)})}catch(i){m.__e(i,n.__v)}})}function Ct(e){return typeof e!="object"||e==null||e.__b&&e.__b>0?e:ie(e)?e.map(Ct):U({},e)}function no(e,t,r,o,n,i,s,a,c){var u,f,l,p,_,h,y,v=r.props||oe,d=t.props,g=t.type;if(g=="svg"?n="http://www.w3.org/2000/svg":g=="math"?n="http://www.w3.org/1998/Math/MathML":n||(n="http://www.w3.org/1999/xhtml"),i!=null){for(u=0;u<i.length;u++)if((_=i[u])&&"setAttribute"in _==!!g&&(g?_.localName==g:_.nodeType==3)){e=_,i[u]=null;break}}if(e==null){if(g==null)return document.createTextNode(d);e=document.createElementNS(n,g,d.is&&d),a&&(m.__m&&m.__m(t,i),a=!1),i=null}if(g==null)v===d||a&&e.data==d||(e.data=d);else{if(i=i&&ne.call(e.childNodes),!a&&i!=null)for(v={},u=0;u<e.attributes.length;u++)v[(_=e.attributes[u]).name]=_.value;for(u in v)if(_=v[u],u!="children"){if(u=="dangerouslySetInnerHTML")l=_;else if(!(u in d)){if(u=="value"&&"defaultValue"in d||u=="checked"&&"defaultChecked"in d)continue;pe(e,u,null,_,n)}}for(u in d)_=d[u],u=="children"?p=_:u=="dangerouslySetInnerHTML"?f=_:u=="value"?h=_:u=="checked"?y=_:a&&typeof _!="function"||v[u]===_||pe(e,u,_,v[u],n);if(f)a||l&&(f.__html==l.__html||f.__html==e.innerHTML)||(e.innerHTML=f.__html),t.__k=[];else if(l&&(e.innerHTML=""),St(t.type=="template"?e.content:e,ie(p)?p:[p],t,r,o,g=="foreignObject"?"http://www.w3.org/1999/xhtml":n,i,s,i?i[0]:r.__k&&$(r,0),a,c),i!=null)for(u=i.length;u--;)Be(i[u]);a||(u="value",g=="progress"&&h==null?e.removeAttribute("value"):h!=null&&(h!==e[u]||g=="progress"&&!h||g=="option"&&h!=v[u])&&pe(e,u,h,v[u],n),u="checked",y!=null&&y!=e[u]&&pe(e,u,y,v[u],n))}return e}function Oe(e,t,r){try{if(typeof e=="function"){var o=typeof e.__u=="function";o&&e.__u(),o&&t==null||(e.__u=e(t))}else e.current=t}catch(n){m.__e(n,r)}}function Et(e,t,r){var o,n;if(m.unmount&&m.unmount(e),(o=e.ref)&&(o.current&&o.current!=e.__e||Oe(o,null,t)),(o=e.__c)!=null){if(o.componentWillUnmount)try{o.componentWillUnmount()}catch(i){m.__e(i,t)}o.base=o.__P=null}if(o=e.__k)for(n=0;n<o.length;n++)o[n]&&Et(o[n],t,r||typeof e.type!="function");r||Be(e.__e),e.__c=e.__=e.__e=void 0}function io(e,t,r){return this.constructor(e,r)}function N(e,t,r){var o,n,i,s;t==document&&(t=document.documentElement),m.__&&m.__(e,t),n=(o=typeof r=="function")?null:r&&r.__k||t.__k,i=[],s=[],ke(t,e=(!o&&r||t).__k=w(R,null,[e]),n||oe,oe,t.namespaceURI,!o&&r?[r]:n?null:t.firstChild?ne.call(t.childNodes):null,i,!o&&r?r:n?n.__e:t.firstChild,o,s),Rt(i,e,s)}function De(e,t){N(e,t,De)}function Pt(e,t,r){var o,n,i,s,a=U({},e.props);for(i in e.type&&e.type.defaultProps&&(s=e.type.defaultProps),t)i=="key"?o=t[i]:i=="ref"?n=t[i]:a[i]=t[i]===void 0&&s!=null?s[i]:t[i];return arguments.length>2&&(a.children=arguments.length>3?ne.call(arguments,2):r),re(e.type,a,o||e.key,n||e.ref,null)}function X(e){function t(r){var o,n;return this.getChildContext||(o=new Set,(n={})[t.__c]=this,this.getChildContext=function(){return n},this.componentWillUnmount=function(){o=null},this.shouldComponentUpdate=function(i){this.props.value!=i.value&&o.forEach(function(s){s.__e=!0,Ue(s)})},this.sub=function(i){o.add(i);var s=i.componentWillUnmount;i.componentWillUnmount=function(){o&&o.delete(i),s&&s.call(i)}}),r.children}return t.__c="__cC"+xt++,t.__=e,t.Provider=t.__l=(t.Consumer=function(r,o){return r.children(o)}).contextType=t,t}var ne,m,ht,eo,V,_t,dt,vt,gt,Te,Ae,Me,xt,oe,bt,to,ie,z=_e(()=>{oe={},bt=[],to=/acit|ex(?:s|g|n|p|$)|rph|grid|ows|mnc|ntw|ine[ch]|zoo|^ord|itera/i,ie=Array.isArray;ne=bt.slice,m={__e:function(e,t,r,o){for(var n,i,s;t=t.__;)if((n=t.__c)&&!n.__)try{if((i=n.constructor)&&i.getDerivedStateFromError!=null&&(n.setState(i.getDerivedStateFromError(e)),s=n.__d),n.componentDidCatch!=null&&(n.componentDidCatch(e,o||{}),s=n.__d),s)return n.__E=n}catch(a){e=a}throw e}},ht=0,eo=function(e){return e!=null&&e.constructor===void 0},E.prototype.setState=function(e,t){var r;r=this.__s!=null&&this.__s!=this.state?this.__s:this.__s=U({},this.state),typeof e=="function"&&(e=e(U({},r),this.props)),e&&U(r,e),e!=null&&this.__v&&(t&&this._sb.push(t),Ue(this))},E.prototype.forceUpdate=function(e){this.__v&&(this.__e=!0,e&&this.__h.push(e),Ue(this))},E.prototype.render=R,V=[],dt=typeof Promise=="function"?Promise.prototype.then.bind(Promise.resolve()):setTimeout,vt=function(e,t){return e.__v.__b-t.__v.__b},me.__r=0,gt=/(PointerCapture)$|Capture$/i,Te=0,Ae=mt(!1),Me=mt(!0),xt=0});function H(e,t){b.__h&&b.__h(x,e,Y||t),Y=0;var r=x.__H||(x.__H={__:[],__h:[]});return e>=r.__.length&&r.__.push({}),r.__[e]}function T(e){return Y=1,se(zt,e)}function se(e,t,r){var o=H(I++,2);if(o.t=e,!o.__c&&(o.__=[r?r(t):zt(void 0,t),function(a){var c=o.__N?o.__N[0]:o.__[0],u=o.t(c,a);c!==u&&(o.__N=[u,o.__[1]],o.__c.setState({}))}],o.__c=x,!x.__f)){var n=function(a,c,u){if(!o.__c.__H)return!0;var f=o.__c.__H.__.filter(function(p){return!!p.__c});if(f.every(function(p){return!p.__N}))return!i||i.call(this,a,c,u);var l=o.__c.props!==a;return f.forEach(function(p){if(p.__N){var _=p.__[0];p.__=p.__N,p.__N=void 0,_!==p.__[0]&&(l=!0)}}),i&&i.call(this,a,c,u)||l};x.__f=!0;var i=x.shouldComponentUpdate,s=x.componentWillUpdate;x.componentWillUpdate=function(a,c,u){if(this.__e){var f=i;i=void 0,n(a,c,u),i=f}s&&s.call(this,a,c,u)},x.shouldComponentUpdate=n}return o.__N||o.__}function A(e,t){var r=H(I++,3);!b.__s&&Ne(r.__H,t)&&(r.__=e,r.u=t,x.__H.__h.push(r))}function W(e,t){var r=H(I++,4);!b.__s&&Ne(r.__H,t)&&(r.__=e,r.u=t,x.__h.push(r))}function B(e){return Y=5,k(function(){return{current:e}},[])}function ve(e,t,r){Y=6,W(function(){if(typeof e=="function"){var o=e(t());return function(){e(null),o&&typeof o=="function"&&o()}}if(e)return e.current=t(),function(){return e.current=null}},r==null?r:r.concat(e))}function k(e,t){var r=H(I++,7);return Ne(r.__H,t)&&(r.__=e(),r.__H=t,r.__h=e),r.__}function L(e,t){return Y=8,k(function(){return e},t)}function J(e){var t=x.context[e.__c],r=H(I++,9);return r.c=e,t?(r.__==null&&(r.__=!0,t.sub(x)),t.props.value):e.__}function ge(e,t){b.useDebugValue&&b.useDebugValue(t?t(e):e)}function so(e){var t=H(I++,10),r=T();return t.__=e,x.componentDidCatch||(x.componentDidCatch=function(o,n){t.__&&t.__(o,n),r[1](o)}),[r[0],function(){r[1](void 0)}]}function xe(){var e=H(I++,11);if(!e.__){for(var t=x.__v;t!==null&&!t.__m&&t.__!==null;)t=t.__;var r=t.__m||(t.__m=[0,0]);e.__="P"+r[0]+"-"+r[1]++}return e.__}function ao(){for(var e;e=Dt.shift();)if(e.__P&&e.__H)try{e.__H.__h.forEach(de),e.__H.__h.forEach(Ie),e.__H.__h=[]}catch(t){e.__H.__h=[],b.__e(t,e.__v)}}function lo(e){var t,r=function(){clearTimeout(o),Ot&&cancelAnimationFrame(t),setTimeout(e)},o=setTimeout(r,35);Ot&&(t=requestAnimationFrame(r))}function de(e){var t=x,r=e.__c;typeof r=="function"&&(e.__c=void 0,r()),x=t}function Ie(e){var t=x;e.__c=e.__(),x=t}function Ne(e,t){return!e||e.length!==t.length||t.some(function(r,o){return r!==e[o]})}function zt(e,t){return typeof t=="function"?t(e):t}var I,x,ze,At,Y,Dt,b,Mt,Ut,Ft,Tt,Bt,kt,Ot,be=_e(()=>{z();Y=0,Dt=[],b=m,Mt=b.__b,Ut=b.__r,Ft=b.diffed,Tt=b.__c,Bt=b.unmount,kt=b.__;b.__b=function(e){x=null,Mt&&Mt(e)},b.__=function(e,t){e&&t.__k&&t.__k.__m&&(e.__m=t.__k.__m),kt&&kt(e,t)},b.__r=function(e){Ut&&Ut(e),I=0;var t=(x=e.__c).__H;t&&(ze===x?(t.__h=[],x.__h=[],t.__.forEach(function(r){r.__N&&(r.__=r.__N),r.u=r.__N=void 0})):(t.__h.forEach(de),t.__h.forEach(Ie),t.__h=[],I=0)),ze=x},b.diffed=function(e){Ft&&Ft(e);var t=e.__c;t&&t.__H&&(t.__H.__h.length&&(Dt.push(t)!==1&&At===b.requestAnimationFrame||((At=b.requestAnimationFrame)||lo)(ao)),t.__H.__.forEach(function(r){r.u&&(r.__H=r.u),r.u=void 0})),ze=x=null},b.__c=function(e,t){t.some(function(r){try{r.__h.forEach(de),r.__h=r.__h.filter(function(o){return!o.__||Ie(o)})}catch(o){t.some(function(n){n.__h&&(n.__h=[])}),t=[],b.__e(o,r.__v)}}),Tt&&Tt(e,t)},b.unmount=function(e){Bt&&Bt(e);var t,r=e.__c;r&&r.__H&&(r.__H.__.forEach(function(o){try{de(o)}catch(n){t=n}}),r.__H=void 0,t&&b.__e(t,r.__v))};Ot=typeof requestAnimationFrame=="function"});var Xe={};lt(Xe,{Children:()=>$t,Component:()=>E,Fragment:()=>R,PureComponent:()=>ye,StrictMode:()=>fr,Suspense:()=>ae,SuspenseList:()=>Z,__SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED:()=>rr,cloneElement:()=>sr,createContext:()=>X,createElement:()=>w,createFactory:()=>or,createPortal:()=>Kt,createRef:()=>he,default:()=>Ro,findDOMNode:()=>lr,flushSync:()=>cr,forwardRef:()=>we,hydrate:()=>tr,isElement:()=>_r,isFragment:()=>nr,isMemo:()=>ir,isValidElement:()=>le,lazy:()=>Zt,memo:()=>Se,render:()=>er,startTransition:()=>We,unmountComponentAtNode:()=>ar,unstable_batchedUpdates:()=>ur,useCallback:()=>L,useContext:()=>J,useDebugValue:()=>ge,useDeferredValue:()=>Ge,useEffect:()=>A,useErrorBoundary:()=>so,useId:()=>xe,useImperativeHandle:()=>ve,useInsertionEffect:()=>qe,useLayoutEffect:()=>W,useMemo:()=>k,useReducer:()=>se,useRef:()=>B,useState:()=>T,useSyncExternalStore:()=>He,useTransition:()=>je,version:()=>wo});function qt(e,t){for(var r in t)e[r]=t[r];return e}function Ve(e,t){for(var r in e)if(r!=="__source"&&!(r in t))return!0;for(var o in t)if(o!=="__source"&&e[o]!==t[o])return!0;return!1}function He(e,t){var r=t(),o=T({t:{__:r,u:t}}),n=o[0].t,i=o[1];return W(function(){n.__=r,n.u=t,Le(n)&&i({t:n})},[e,r,t]),A(function(){return Le(n)&&i({t:n}),e(function(){Le(n)&&i({t:n})})},[e]),r}function Le(e){var t,r,o=e.u,n=e.__;try{var i=o();return!((t=n)===(r=i)&&(t!==0||1/t==1/r)||t!=t&&r!=r)}catch{return!0}}function We(e){e()}function Ge(e){return e}function je(){return[!1,We]}function ye(e,t){this.props=e,this.context=t}function Se(e,t){function r(n){var i=this.props.ref,s=i==n.ref;return!s&&i&&(i.call?i(null):i.current=null),t?!t(this.props,n)||!s:Ve(this.props,n)}function o(n){return this.shouldComponentUpdate=r,w(e,n)}return o.displayName="Memo("+(e.displayName||e.name)+")",o.prototype.isReactComponent=!0,o.__f=!0,o.type=e,o}function we(e){function t(r){var o=qt({},r);return delete o.ref,e(o,r.ref||null)}return t.$$typeof=uo,t.render=e,t.prototype.isReactComponent=t.__f=!0,t.displayName="ForwardRef("+(e.displayName||e.name)+")",t}function Xt(e,t,r){return e&&(e.__c&&e.__c.__H&&(e.__c.__H.__.forEach(function(o){typeof o.__c=="function"&&o.__c()}),e.__c.__H=null),(e=qt({},e)).__c!=null&&(e.__c.__P===r&&(e.__c.__P=t),e.__c.__e=!0,e.__c=null),e.__k=e.__k&&e.__k.map(function(o){return Xt(o,t,r)})),e}function Yt(e,t,r){return e&&r&&(e.__v=null,e.__k=e.__k&&e.__k.map(function(o){return Yt(o,t,r)}),e.__c&&e.__c.__P===t&&(e.__e&&r.appendChild(e.__e),e.__c.__e=!0,e.__c.__P=r)),e}function ae(){this.__u=0,this.o=null,this.__b=null}function Jt(e){var t=e.__.__c;return t&&t.__a&&t.__a(e)}function Zt(e){var t,r,o,n=null;function i(s){if(t||(t=e()).then(function(a){a&&(n=a.default||a),o=!0},function(a){r=a,o=!0}),r)throw r;if(!o)throw t;return n?w(n,s):null}return i.displayName="Lazy",i.__f=!0,i}function Z(){this.i=null,this.l=null}function fo(e){return this.getChildContext=function(){return e.context},e.children}function _o(e){var t=this,r=e.h;if(t.componentWillUnmount=function(){N(null,t.v),t.v=null,t.h=null},t.h&&t.h!==r&&t.componentWillUnmount(),!t.v){for(var o=t.__v;o!==null&&!o.__m&&o.__!==null;)o=o.__;t.h=r,t.v={nodeType:1,parentNode:r,childNodes:[],__k:{__m:o.__m},contains:function(){return!0},insertBefore:function(n,i){this.childNodes.push(n),t.h.insertBefore(n,i)},removeChild:function(n){this.childNodes.splice(this.childNodes.indexOf(n)>>>1,1),t.h.removeChild(n)}}}N(w(fo,{context:t.context},e.__v),t.v)}function Kt(e,t){var r=w(_o,{__v:e,h:t});return r.containerInfo=t,r}function er(e,t,r){return t.__k==null&&(t.textContent=""),N(e,t),typeof r=="function"&&r(),e?e.__c:null}function tr(e,t,r){return De(e,t),typeof r=="function"&&r(),e?e.__c:null}function xo(){}function bo(){return this.cancelBubble}function yo(){return this.defaultPrevented}function or(e){return w.bind(null,e)}function le(e){return!!e&&e.$$typeof===Qt}function nr(e){return le(e)&&e.type===R}function ir(e){return!!e&&!!e.displayName&&(typeof e.displayName=="string"||e.displayName instanceof String)&&e.displayName.startsWith("Memo(")}function sr(e){return le(e)?Pt.apply(null,arguments):e}function ar(e){return!!e.__k&&(N(null,e),!0)}function lr(e){return e&&(e.base||e.nodeType===1&&e)||null}var qe,It,uo,Nt,$t,co,Lt,Vt,Qt,po,mo,ho,vo,go,Ht,$e,So,Wt,Gt,jt,rr,wo,ur,cr,fr,_r,Ro,G=_e(()=>{z();z();be();be();qe=W;(ye.prototype=new E).isPureReactComponent=!0,ye.prototype.shouldComponentUpdate=function(e,t){return Ve(this.props,e)||Ve(this.state,t)};It=m.__b;m.__b=function(e){e.type&&e.type.__f&&e.ref&&(e.props.ref=e.ref,e.ref=null),It&&It(e)};uo=typeof Symbol<"u"&&Symbol.for&&Symbol.for("react.forward_ref")||3911;Nt=function(e,t){return e==null?null:F(F(e).map(t))},$t={map:Nt,forEach:Nt,count:function(e){return e?F(e).length:0},only:function(e){var t=F(e);if(t.length!==1)throw"Children.only";return t[0]},toArray:F},co=m.__e;m.__e=function(e,t,r,o){if(e.then){for(var n,i=t;i=i.__;)if((n=i.__c)&&n.__c)return t.__e==null&&(t.__e=r.__e,t.__k=r.__k),n.__c(e,t)}co(e,t,r,o)};Lt=m.unmount;m.unmount=function(e){var t=e.__c;t&&t.__R&&t.__R(),t&&32&e.__u&&(e.type=null),Lt&&Lt(e)},(ae.prototype=new E).__c=function(e,t){var r=t.__c,o=this;o.o==null&&(o.o=[]),o.o.push(r);var n=Jt(o.__v),i=!1,s=function(){i||(i=!0,r.__R=null,n?n(a):a())};r.__R=s;var a=function(){if(!--o.__u){if(o.state.__a){var c=o.state.__a;o.__v.__k[0]=Yt(c,c.__c.__P,c.__c.__O)}var u;for(o.setState({__a:o.__b=null});u=o.o.pop();)u.forceUpdate()}};o.__u++||32&t.__u||o.setState({__a:o.__b=o.__v.__k[0]}),e.then(s,s)},ae.prototype.componentWillUnmount=function(){this.o=[]},ae.prototype.render=function(e,t){if(this.__b){if(this.__v.__k){var r=document.createElement("div"),o=this.__v.__k[0].__c;this.__v.__k[0]=Xt(this.__b,r,o.__O=o.__P)}this.__b=null}var n=t.__a&&w(R,null,e.fallback);return n&&(n.__u&=-33),[w(R,null,t.__a?null:e.children),n]};Vt=function(e,t,r){if(++r[1]===r[0]&&e.l.delete(t),e.props.revealOrder&&(e.props.revealOrder[0]!=="t"||!e.l.size))for(r=e.i;r;){for(;r.length>3;)r.pop()();if(r[1]<r[0])break;e.i=r=r[2]}};(Z.prototype=new E).__a=function(e){var t=this,r=Jt(t.__v),o=t.l.get(e);return o[0]++,function(n){var i=function(){t.props.revealOrder?(o.push(n),Vt(t,e,o)):n()};r?r(i):i()}},Z.prototype.render=function(e){this.i=null,this.l=new Map;var t=F(e.children);e.revealOrder&&e.revealOrder[0]==="b"&&t.reverse();for(var r=t.length;r--;)this.l.set(t[r],this.i=[1,0,this.i]);return e.children},Z.prototype.componentDidUpdate=Z.prototype.componentDidMount=function(){var e=this;this.l.forEach(function(t,r){Vt(e,r,t)})};Qt=typeof Symbol<"u"&&Symbol.for&&Symbol.for("react.element")||60103,po=/^(?:accent|alignment|arabic|baseline|cap|clip(?!PathU)|color|dominant|fill|flood|font|glyph(?!R)|horiz|image(!S)|letter|lighting|marker(?!H|W|U)|overline|paint|pointer|shape|stop|strikethrough|stroke|text(?!L)|transform|underline|unicode|units|v|vector|vert|word|writing|x(?!C))[A-Z]/,mo=/^on(Ani|Tra|Tou|BeforeInp|Compo)/,ho=/[A-Z0-9]/g,vo=typeof document<"u",go=function(e){return(typeof Symbol<"u"&&typeof Symbol()=="symbol"?/fil|che|rad/:/fil|che|ra/).test(e)};E.prototype.isReactComponent={},["componentWillMount","componentWillReceiveProps","componentWillUpdate"].forEach(function(e){Object.defineProperty(E.prototype,e,{configurable:!0,get:function(){return this["UNSAFE_"+e]},set:function(t){Object.defineProperty(this,e,{configurable:!0,writable:!0,value:t})}})});Ht=m.event;m.event=function(e){return Ht&&(e=Ht(e)),e.persist=xo,e.isPropagationStopped=bo,e.isDefaultPrevented=yo,e.nativeEvent=e};So={enumerable:!1,configurable:!0,get:function(){return this.class}},Wt=m.vnode;m.vnode=function(e){typeof e.type=="string"&&(function(t){var r=t.props,o=t.type,n={},i=o.indexOf("-")===-1;for(var s in r){var a=r[s];if(!(s==="value"&&"defaultValue"in r&&a==null||vo&&s==="children"&&o==="noscript"||s==="class"||s==="className")){var c=s.toLowerCase();s==="defaultValue"&&"value"in r&&r.value==null?s="value":s==="download"&&a===!0?a="":c==="translate"&&a==="no"?a=!1:c[0]==="o"&&c[1]==="n"?c==="ondoubleclick"?s="ondblclick":c!=="onchange"||o!=="input"&&o!=="textarea"||go(r.type)?c==="onfocus"?s="onfocusin":c==="onblur"?s="onfocusout":mo.test(s)&&(s=c):c=s="oninput":i&&po.test(s)?s=s.replace(ho,"-$&").toLowerCase():a===null&&(a=void 0),c==="oninput"&&n[s=c]&&(s="oninputCapture"),n[s]=a}}o=="select"&&n.multiple&&Array.isArray(n.value)&&(n.value=F(r.children).forEach(function(u){u.props.selected=n.value.indexOf(u.props.value)!=-1})),o=="select"&&n.defaultValue!=null&&(n.value=F(r.children).forEach(function(u){u.props.selected=n.multiple?n.defaultValue.indexOf(u.props.value)!=-1:n.defaultValue==u.props.value})),r.class&&!r.className?(n.class=r.class,Object.defineProperty(n,"className",So)):(r.className&&!r.class||r.class&&r.className)&&(n.class=n.className=r.className),t.props=n})(e),e.$$typeof=Qt,Wt&&Wt(e)};Gt=m.__r;m.__r=function(e){Gt&&Gt(e),$e=e.__c};jt=m.diffed;m.diffed=function(e){jt&&jt(e);var t=e.props,r=e.__e;r!=null&&e.type==="textarea"&&"value"in t&&t.value!==r.value&&(r.value=t.value==null?"":t.value),$e=null};rr={ReactCurrentDispatcher:{current:{readContext:function(e){return $e.__n[e.__c].props.value},useCallback:L,useContext:J,useDebugValue:ge,useDeferredValue:Ge,useEffect:A,useId:xe,useImperativeHandle:ve,useInsertionEffect:qe,useLayoutEffect:W,useMemo:k,useReducer:se,useRef:B,useState:T,useSyncExternalStore:He,useTransition:je}}},wo="18.3.1";ur=function(e,t){return e(t)},cr=function(e,t){return e(t)},fr=R,_r=le,Ro={useState:T,useId:xe,useReducer:se,useEffect:A,useLayoutEffect:W,useInsertionEffect:qe,useTransition:je,useDeferredValue:Ge,useSyncExternalStore:He,startTransition:We,useRef:B,useImperativeHandle:ve,useMemo:k,useCallback:L,useContext:J,useDebugValue:ge,version:"18.3.1",Children:$t,render:er,hydrate:tr,unmountComponentAtNode:ar,createPortal:Kt,createElement:w,createContext:X,createFactory:or,cloneElement:sr,createRef:he,Fragment:R,isValidElement:le,isElement:_r,isFragment:nr,isMemo:ir,findDOMNode:lr,Component:E,PureComponent:ye,memo:Se,forwardRef:we,flushSync:cr,unstable_batchedUpdates:ur,StrictMode:fr,Suspense:ae,SuspenseList:Z,lazy:Zt,__SECRET_INTERNALS_DO_NOT_USE_OR_YOU_WILL_BE_FIRED:rr}});var wr={};lt(wr,{Fragment:()=>R,jsx:()=>j,jsxAttr:()=>No,jsxDEV:()=>j,jsxEscape:()=>Sr,jsxTemplate:()=>zo,jsxs:()=>j});function et(e){if(e.length===0||Bo.test(e)===!1)return e;for(var t=0,r=0,o="",n="";r<e.length;r++){switch(e.charCodeAt(r)){case 34:n="&quot;";break;case 38:n="&amp;";break;case 60:n="&lt;";break;default:continue}r!==t&&(o+=e.slice(t,r)),o+=n,t=r+1}return r!==t&&(o+=e.slice(t,r)),o}function j(e,t,r,o,n,i){t||(t={});var s,a,c=t;if("ref"in c)for(a in c={},t)a=="ref"?s=t[a]:c[a]=t[a];var u={type:e,props:c,key:r,ref:s,__k:null,__:null,__b:0,__e:null,__c:null,constructor:void 0,__v:--Oo,__i:-1,__u:0,__source:n,__self:i};if(typeof e=="function"&&(s=e.defaultProps))for(a in s)c[a]===void 0&&(c[a]=s[a]);return m.vnode&&m.vnode(u),u}function zo(e){var t=j(R,{tpl:e,exprs:[].slice.call(arguments,1)});return t.key=t.__v,t}function No(e,t){if(m.attr){var r=m.attr(e,t);if(typeof r=="string")return r}if(t=(function(c){return c!==null&&typeof c=="object"&&typeof c.valueOf=="function"?c.valueOf():c})(t),e==="ref"||e==="key")return"";if(e==="style"&&typeof t=="object"){var o="";for(var n in t){var i=t[n];if(i!=null&&i!==""){var s=n[0]=="-"?n:yr[n]||(yr[n]=n.replace(Io,"-$&").toLowerCase()),a=";";typeof i!="number"||s.startsWith("--")||ko.test(s)||(a="px;"),o=o+s+":"+i+a}}return e+'="'+et(o)+'"'}return t==null||t===!1||typeof t=="function"||typeof t=="object"?"":t===!0?e:e+'="'+et(""+t)+'"'}function Sr(e){if(e==null||typeof e=="boolean"||typeof e=="function")return null;if(typeof e=="object"){if(e.constructor===void 0)return e;if(Do(e)){for(var t=0;t<e.length;t++)e[t]=Sr(e[t]);return e}}return et(""+e)}var Bo,ko,Oo,Do,yr,Io,ee=_e(()=>{z();z();Bo=/["&<]/;ko=/acit|ex(?:s|g|n|p|$)|rph|grid|ows|mnc|ntw|ine[ch]|zoo|^ord|itera/i,Oo=0,Do=Array.isArray;yr={},Io=/[A-Z]/g});var tt=Qr((xn,Rr)=>{G();Rr.exports=(ee(),ft(wr))});G();var pr=`#version 300 es
precision mediump float;

layout(location = 0) in vec4 a_position;

uniform vec2 u_resolution;
uniform float u_pixelRatio;
uniform float u_imageAspectRatio;
uniform float u_originX;
uniform float u_originY;
uniform float u_worldWidth;
uniform float u_worldHeight;
uniform float u_fit;
uniform float u_scale;
uniform float u_rotation;
uniform float u_offsetX;
uniform float u_offsetY;

out vec2 v_objectUV;
out vec2 v_objectBoxSize;
out vec2 v_responsiveUV;
out vec2 v_responsiveBoxGivenSize;
out vec2 v_patternUV;
out vec2 v_patternBoxSize;
out vec2 v_imageUV;

vec3 getBoxSize(float boxRatio, vec2 givenBoxSize) {
  vec2 box = vec2(0.);
  // fit = none
  box.x = boxRatio * min(givenBoxSize.x / boxRatio, givenBoxSize.y);
  float noFitBoxWidth = box.x;
  if (u_fit == 1.) { // fit = contain
    box.x = boxRatio * min(u_resolution.x / boxRatio, u_resolution.y);
  } else if (u_fit == 2.) { // fit = cover
    box.x = boxRatio * max(u_resolution.x / boxRatio, u_resolution.y);
  }
  box.y = box.x / boxRatio;
  return vec3(box, noFitBoxWidth);
}

void main() {
  gl_Position = a_position;

  vec2 uv = gl_Position.xy * .5;
  vec2 boxOrigin = vec2(.5 - u_originX, u_originY - .5);
  vec2 givenBoxSize = vec2(u_worldWidth, u_worldHeight);
  givenBoxSize = max(givenBoxSize, vec2(1.)) * u_pixelRatio;
  float r = u_rotation * 3.14159265358979323846 / 180.;
  mat2 graphicRotation = mat2(cos(r), sin(r), -sin(r), cos(r));
  vec2 graphicOffset = vec2(-u_offsetX, u_offsetY);


  // ===================================================

  float fixedRatio = 1.;
  vec2 fixedRatioBoxGivenSize = vec2(
  (u_worldWidth == 0.) ? u_resolution.x : givenBoxSize.x,
  (u_worldHeight == 0.) ? u_resolution.y : givenBoxSize.y
  );

  v_objectBoxSize = getBoxSize(fixedRatio, fixedRatioBoxGivenSize).xy;
  vec2 objectWorldScale = u_resolution.xy / v_objectBoxSize;

  v_objectUV = uv;
  v_objectUV *= objectWorldScale;
  v_objectUV += boxOrigin * (objectWorldScale - 1.);
  v_objectUV += graphicOffset;
  v_objectUV /= u_scale;
  v_objectUV = graphicRotation * v_objectUV;

  // ===================================================

  v_responsiveBoxGivenSize = vec2(
  (u_worldWidth == 0.) ? u_resolution.x : givenBoxSize.x,
  (u_worldHeight == 0.) ? u_resolution.y : givenBoxSize.y
  );
  float responsiveRatio = v_responsiveBoxGivenSize.x / v_responsiveBoxGivenSize.y;
  vec2 responsiveBoxSize = getBoxSize(responsiveRatio, v_responsiveBoxGivenSize).xy;
  vec2 responsiveBoxScale = u_resolution.xy / responsiveBoxSize;

  #ifdef ADD_HELPERS
  v_responsiveHelperBox = uv;
  v_responsiveHelperBox *= responsiveBoxScale;
  v_responsiveHelperBox += boxOrigin * (responsiveBoxScale - 1.);
  #endif

  v_responsiveUV = uv;
  v_responsiveUV *= responsiveBoxScale;
  v_responsiveUV += boxOrigin * (responsiveBoxScale - 1.);
  v_responsiveUV += graphicOffset;
  v_responsiveUV /= u_scale;
  v_responsiveUV.x *= responsiveRatio;
  v_responsiveUV = graphicRotation * v_responsiveUV;
  v_responsiveUV.x /= responsiveRatio;

  // ===================================================

  float patternBoxRatio = givenBoxSize.x / givenBoxSize.y;
  vec2 patternBoxGivenSize = vec2(
  (u_worldWidth == 0.) ? u_resolution.x : givenBoxSize.x,
  (u_worldHeight == 0.) ? u_resolution.y : givenBoxSize.y
  );
  patternBoxRatio = patternBoxGivenSize.x / patternBoxGivenSize.y;

  vec3 boxSizeData = getBoxSize(patternBoxRatio, patternBoxGivenSize);
  v_patternBoxSize = boxSizeData.xy;
  float patternBoxNoFitBoxWidth = boxSizeData.z;
  vec2 patternBoxScale = u_resolution.xy / v_patternBoxSize;

  v_patternUV = uv;
  v_patternUV += graphicOffset / patternBoxScale;
  v_patternUV += boxOrigin;
  v_patternUV -= boxOrigin / patternBoxScale;
  v_patternUV *= u_resolution.xy;
  v_patternUV /= u_pixelRatio;
  if (u_fit > 0.) {
    v_patternUV *= (patternBoxNoFitBoxWidth / v_patternBoxSize.x);
  }
  v_patternUV /= u_scale;
  v_patternUV = graphicRotation * v_patternUV;
  v_patternUV += boxOrigin / patternBoxScale;
  v_patternUV -= boxOrigin;
  // x100 is a default multiplier between vertex and fragmant shaders
  // we use it to avoid UV presision issues
  v_patternUV *= .01;

  // ===================================================

  vec2 imageBoxSize;
  if (u_fit == 1.) { // contain
    imageBoxSize.x = min(u_resolution.x / u_imageAspectRatio, u_resolution.y) * u_imageAspectRatio;
  } else if (u_fit == 2.) { // cover
    imageBoxSize.x = max(u_resolution.x / u_imageAspectRatio, u_resolution.y) * u_imageAspectRatio;
  } else {
    imageBoxSize.x = min(10.0, 10.0 / u_imageAspectRatio * u_imageAspectRatio);
  }
  imageBoxSize.y = imageBoxSize.x / u_imageAspectRatio;
  vec2 imageBoxScale = u_resolution.xy / imageBoxSize;

  v_imageUV = uv;
  v_imageUV *= imageBoxScale;
  v_imageUV += boxOrigin * (imageBoxScale - 1.);
  v_imageUV += graphicOffset;
  v_imageUV /= u_scale;
  v_imageUV.x *= u_imageAspectRatio;
  v_imageUV = graphicRotation * v_imageUV;
  v_imageUV.x /= u_imageAspectRatio;

  v_imageUV += .5;
  v_imageUV.y = 1. - v_imageUV.y;
}`;var mr=1920*1080*4,ue=class{parentElement;canvasElement;gl;program=null;uniformLocations={};fragmentShader;rafId=null;lastRenderTime=0;currentFrame=0;speed=0;currentSpeed=0;providedUniforms;mipmaps=[];hasBeenDisposed=!1;resolutionChanged=!0;textures=new Map;minPixelRatio;maxPixelCount;isSafari=Po();uniformCache={};textureUnitMap=new Map;ownerDocument;constructor(t,r,o,n,i=0,s=0,a=2,c=mr,u=[]){if(t?.nodeType===1)this.parentElement=t;else throw new Error("Paper Shaders: parent element must be an HTMLElement");if(this.ownerDocument=t.ownerDocument,!this.ownerDocument.querySelector("style[data-paper-shader]")){let p=this.ownerDocument.createElement("style");p.innerHTML=Eo,p.setAttribute("data-paper-shader",""),this.ownerDocument.head.prepend(p)}let f=this.ownerDocument.createElement("canvas");this.canvasElement=f,this.parentElement.prepend(f),this.fragmentShader=r,this.providedUniforms=o,this.mipmaps=u,this.currentFrame=s,this.minPixelRatio=a,this.maxPixelCount=c;let l=f.getContext("webgl2",{antialias:!1,depth:!1,stencil:!1,...n});if(!l)throw new Error("Paper Shaders: WebGL is not supported in this browser");this.gl=l,this.gl.pixelStorei(this.gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,!0),this.initProgram(),this.setupPositionAttribute(),this.setupUniforms(),this.setUniformValues(this.providedUniforms),this.setupResizeObserver(),visualViewport?.addEventListener("resize",this.handleVisualViewportChange),this.setupIntersectionObserver(),this.setSpeed(i),this.parentElement.setAttribute("data-paper-shader",""),this.parentElement.paperShaderMount=this,this.ownerDocument.addEventListener("visibilitychange",this.handleDocumentVisibilityChange)}initProgram=()=>{let t=Co(this.gl,pr,this.fragmentShader);t&&(this.program=t,this.gl.useProgram(t))};setupPositionAttribute=()=>{let t=this.gl.getAttribLocation(this.program,"a_position"),r=this.gl.createBuffer();this.gl.bindBuffer(this.gl.ARRAY_BUFFER,r);let o=[-1,-1,1,-1,-1,1,-1,1,1,-1,1,1];this.gl.bufferData(this.gl.ARRAY_BUFFER,new Float32Array(o),this.gl.STATIC_DRAW),this.gl.enableVertexAttribArray(t),this.gl.vertexAttribPointer(t,2,this.gl.FLOAT,!1,0,0)};setupUniforms=()=>{let t={u_time:this.gl.getUniformLocation(this.program,"u_time"),u_pixelRatio:this.gl.getUniformLocation(this.program,"u_pixelRatio"),u_resolution:this.gl.getUniformLocation(this.program,"u_resolution")};Object.entries(this.providedUniforms).forEach(([r,o])=>{if(t[r]=this.gl.getUniformLocation(this.program,r),o instanceof HTMLImageElement){let n=`${r}AspectRatio`;t[n]=this.gl.getUniformLocation(this.program,n)}}),this.uniformLocations=t};renderScale=1;parentWidth=0;parentHeight=0;parentDevicePixelWidth=0;parentDevicePixelHeight=0;devicePixelsSupported=!1;intersectionObserver=null;isInViewport=!0;resizeObserver=null;setupResizeObserver=()=>{this.resizeObserver=new ResizeObserver(([t])=>{if(t?.borderBoxSize[0]){let r=t.devicePixelContentBoxSize?.[0];r!==void 0&&(this.devicePixelsSupported=!0,this.parentDevicePixelWidth=r.inlineSize,this.parentDevicePixelHeight=r.blockSize),this.parentWidth=t.borderBoxSize[0].inlineSize,this.parentHeight=t.borderBoxSize[0].blockSize}this.handleResize()}),this.resizeObserver.observe(this.canvasElement)};setupIntersectionObserver=()=>{let t=this.ownerDocument.defaultView;t?.IntersectionObserver&&(this.intersectionObserver=new t.IntersectionObserver(([r])=>{this.isInViewport=r?.isIntersecting??!0,this.updateCurrentSpeed()}),this.intersectionObserver.observe(this.parentElement))};handleVisualViewportChange=()=>{this.resizeObserver?.disconnect(),this.setupResizeObserver()};handleResize=()=>{let t=0,r=0,o=Math.max(1,window.devicePixelRatio),n=visualViewport?.scale??1;if(this.devicePixelsSupported){let f=Math.max(1,this.minPixelRatio/o);t=this.parentDevicePixelWidth*f*n,r=this.parentDevicePixelHeight*f*n}else{let f=Math.max(o,this.minPixelRatio)*n;if(this.isSafari){let l=Ao(this.ownerDocument);f*=Math.max(1,l)}t=Math.round(this.parentWidth)*f,r=Math.round(this.parentHeight)*f}let i=Math.sqrt(this.maxPixelCount)/Math.sqrt(t*r),s=Math.min(1,i),a=Math.round(t*s),c=Math.round(r*s),u=a/Math.round(this.parentWidth);(this.canvasElement.width!==a||this.canvasElement.height!==c||this.renderScale!==u)&&(this.renderScale=u,this.canvasElement.width=a,this.canvasElement.height=c,this.resolutionChanged=!0,this.gl.viewport(0,0,this.gl.canvas.width,this.gl.canvas.height),this.render(performance.now()))};render=t=>{if(this.hasBeenDisposed)return;if(this.program===null){console.warn("Tried to render before program or gl was initialized");return}let r=t-this.lastRenderTime;this.lastRenderTime=t,this.currentSpeed!==0&&(this.currentFrame+=r*this.currentSpeed),this.gl.clear(this.gl.COLOR_BUFFER_BIT),this.gl.uniform1f(this.uniformLocations.u_time,this.currentFrame*.001),this.resolutionChanged&&(this.gl.uniform2f(this.uniformLocations.u_resolution,this.gl.canvas.width,this.gl.canvas.height),this.gl.uniform1f(this.uniformLocations.u_pixelRatio,this.renderScale),this.resolutionChanged=!1),this.gl.drawArrays(this.gl.TRIANGLES,0,6),this.currentSpeed!==0?this.requestRender():this.rafId=null};requestRender=()=>{this.rafId!==null&&cancelAnimationFrame(this.rafId),this.rafId=requestAnimationFrame(this.render)};setTextureUniform=(t,r)=>{if(!r.complete||r.naturalWidth===0)throw new Error(`Paper Shaders: image for uniform ${t} must be fully loaded`);let{texture:o,textureUnit:n}=this.createTexture(t);this.gl.texImage2D(this.gl.TEXTURE_2D,0,this.gl.RGBA,this.gl.RGBA,this.gl.UNSIGNED_BYTE,r),this.mipmaps.includes(t)&&(this.gl.generateMipmap(this.gl.TEXTURE_2D),this.gl.texParameteri(this.gl.TEXTURE_2D,this.gl.TEXTURE_MIN_FILTER,this.gl.LINEAR_MIPMAP_LINEAR));let i=this.gl.getError();if(i!==this.gl.NO_ERROR||o===null){console.error("Paper Shaders: WebGL error when uploading texture:",i);return}this.textures.set(t,o);let s=this.uniformLocations[t];if(s){this.gl.uniform1i(s,n);let a=`${t}AspectRatio`,c=this.uniformLocations[a];if(c){let u=r.naturalWidth/r.naturalHeight;this.gl.uniform1f(c,u)}}};createTexture=t=>{let r=this.textures.get(t);r&&this.gl.deleteTexture(r),this.textureUnitMap.has(t)||this.textureUnitMap.set(t,this.textureUnitMap.size);let o=this.textureUnitMap.get(t);this.gl.activeTexture(this.gl.TEXTURE0+o);let n=this.gl.createTexture();return this.gl.bindTexture(this.gl.TEXTURE_2D,n),this.gl.texParameteri(this.gl.TEXTURE_2D,this.gl.TEXTURE_WRAP_S,this.gl.CLAMP_TO_EDGE),this.gl.texParameteri(this.gl.TEXTURE_2D,this.gl.TEXTURE_WRAP_T,this.gl.CLAMP_TO_EDGE),this.gl.texParameteri(this.gl.TEXTURE_2D,this.gl.TEXTURE_MIN_FILTER,this.gl.LINEAR),this.gl.texParameteri(this.gl.TEXTURE_2D,this.gl.TEXTURE_MAG_FILTER,this.gl.LINEAR),{texture:n,textureUnit:o}};areUniformValuesEqual=(t,r)=>t===r?!0:Array.isArray(t)&&Array.isArray(r)&&t.length===r.length?t.every((o,n)=>this.areUniformValuesEqual(o,r[n])):!1;setUniformValues=t=>{Object.entries(t).forEach(([r,o])=>{let n=o;if(o instanceof HTMLImageElement&&(n=`${o.src.slice(0,200)}|${o.naturalWidth}x${o.naturalHeight}`),this.areUniformValuesEqual(this.uniformCache[r],n))return;this.uniformCache[r]=n;let i=this.uniformLocations[r];if(!i){console.warn(`Uniform location for ${r} not found`);return}if(o instanceof HTMLImageElement)this.setTextureUniform(r,o);else if(Array.isArray(o)){let s=null,a=null;if(o[0]!==void 0&&Array.isArray(o[0])){let c=o[0].length;if(o.every(u=>u.length===c))s=o.flat(),a=c;else{console.warn(`All child arrays must be the same length for ${r}`);return}}else s=o,a=s.length;switch(a){case 2:this.gl.uniform2fv(i,s);break;case 3:this.gl.uniform3fv(i,s);break;case 4:this.gl.uniform4fv(i,s);break;case 9:this.gl.uniformMatrix3fv(i,!1,s);break;case 16:this.gl.uniformMatrix4fv(i,!1,s);break;default:console.warn(`Unsupported uniform array length: ${a}`)}}else typeof o=="number"?this.gl.uniform1f(i,o):typeof o=="boolean"?this.gl.uniform1i(i,o?1:0):console.warn(`Unsupported uniform type for ${r}: ${typeof o}`)})};getCurrentFrame=()=>this.currentFrame;setFrame=t=>{this.currentFrame=t,this.lastRenderTime=performance.now(),this.renderUnlessAnimating()};setSpeed=(t=1)=>{this.speed=t,this.updateCurrentSpeed()};updateCurrentSpeed=()=>{this.setCurrentSpeed(this.ownerDocument.hidden||!this.isInViewport?0:this.speed)};setCurrentSpeed=t=>{this.currentSpeed=t,this.rafId===null&&t!==0&&(this.lastRenderTime=performance.now(),this.rafId=requestAnimationFrame(this.render)),this.rafId!==null&&t===0&&(cancelAnimationFrame(this.rafId),this.rafId=null)};setMaxPixelCount=(t=mr)=>{this.maxPixelCount=t,this.handleResize()};setMinPixelRatio=(t=2)=>{this.minPixelRatio=t,this.handleResize()};setUniforms=t=>{this.setUniformValues(t),this.providedUniforms={...this.providedUniforms,...t},this.renderUnlessAnimating()};renderUnlessAnimating=()=>{this.rafId===null&&this.render(performance.now())};handleDocumentVisibilityChange=()=>{this.updateCurrentSpeed()};dispose=()=>{this.hasBeenDisposed=!0,this.rafId!==null&&(cancelAnimationFrame(this.rafId),this.rafId=null),this.gl&&this.program&&(this.textures.forEach(t=>{this.gl.deleteTexture(t)}),this.textures.clear(),this.gl.deleteProgram(this.program),this.program=null,this.gl.bindBuffer(this.gl.ARRAY_BUFFER,null),this.gl.bindBuffer(this.gl.ELEMENT_ARRAY_BUFFER,null),this.gl.bindRenderbuffer(this.gl.RENDERBUFFER,null),this.gl.bindFramebuffer(this.gl.FRAMEBUFFER,null),this.gl.getError()),this.gl.getExtension("WEBGL_lose_context")?.loseContext(),this.resizeObserver&&(this.resizeObserver.disconnect(),this.resizeObserver=null),this.intersectionObserver&&(this.intersectionObserver.disconnect(),this.intersectionObserver=null),visualViewport?.removeEventListener("resize",this.handleVisualViewportChange),this.ownerDocument.removeEventListener("visibilitychange",this.handleDocumentVisibilityChange),this.uniformLocations={},this.canvasElement.remove(),delete this.parentElement.paperShaderMount}};function hr(e,t,r){let o=e.createShader(t);return o?(e.shaderSource(o,r),e.compileShader(o),e.getShaderParameter(o,e.COMPILE_STATUS)?o:(console.error("An error occurred compiling the shaders: "+e.getShaderInfoLog(o)),e.deleteShader(o),null)):null}function Co(e,t,r){let o=e.getShaderPrecisionFormat(e.FRAGMENT_SHADER,e.MEDIUM_FLOAT),n=o?o.precision:null;n&&n<23&&(t=t.replace(/precision\s+(lowp|mediump)\s+float;/g,"precision highp float;"),r=r.replace(/precision\s+(lowp|mediump)\s+float/g,"precision highp float").replace(/\b(uniform|varying|attribute)\s+(lowp|mediump)\s+(\w+)/g,"$1 highp $3"));let i=hr(e,e.VERTEX_SHADER,t),s=hr(e,e.FRAGMENT_SHADER,r);if(!i||!s)return null;let a=e.createProgram();return a?(e.attachShader(a,i),e.attachShader(a,s),e.linkProgram(a),e.getProgramParameter(a,e.LINK_STATUS)?(e.detachShader(a,i),e.detachShader(a,s),e.deleteShader(i),e.deleteShader(s),a):(console.error("Unable to initialize the shader program: "+e.getProgramInfoLog(a)),e.deleteProgram(a),e.deleteShader(i),e.deleteShader(s),null)):null}var Eo=`@layer paper-shaders {
  :where([data-paper-shader]) {
    isolation: isolate;
    position: relative;

    & > canvas {
      contain: strict;
      display: block;
      position: absolute;
      inset: 0;
      z-index: -1;
      width: 100%;
      height: 100%;
      border-radius: inherit;
      corner-shape: inherit;
    }
  }
}`;function Po(){let e=navigator.userAgent.toLowerCase();return e.includes("safari")&&!e.includes("chrome")&&!e.includes("android")}function Ao(e){let t=visualViewport?.scale??1,r=visualViewport?.width??window.innerWidth,o=window.innerWidth-e.documentElement.clientWidth,n=t*r+o,i=outerWidth/n,s=Math.round(100*i);return s%5===0?s/100:s===33?1/3:s===67?2/3:s===133?4/3:i}var K={fit:"contain",scale:1,rotation:0,offsetX:0,offsetY:0,originX:.5,originY:.5,worldWidth:0,worldHeight:0};var Ye={none:0,contain:1,cover:2};var dr=`
#define TWO_PI 6.28318530718
#define PI 3.14159265358979323846
`,vr=`
vec2 rotate(vec2 uv, float th) {
  return mat2(cos(th), sin(th), -sin(th), cos(th)) * uv;
}
`;var gr=`
  color += 1. / 256. * (fract(sin(dot(.014 * gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453123) - .5);
`,xr=`
vec3 permute(vec3 x) { return mod(((x * 34.0) + 1.0) * x, 289.0); }
float snoise(vec2 v) {
  const vec4 C = vec4(0.211324865405187, 0.366025403784439,
    -0.577350269189626, 0.024390243902439);
  vec2 i = floor(v + dot(v, C.yy));
  vec2 x0 = v - i + dot(i, C.xx);
  vec2 i1;
  i1 = (x0.x > x0.y) ? vec2(1.0, 0.0) : vec2(0.0, 1.0);
  vec4 x12 = x0.xyxy + C.xxzz;
  x12.xy -= i1;
  i = mod(i, 289.0);
  vec3 p = permute(permute(i.y + vec3(0.0, i1.y, 1.0))
    + i.x + vec3(0.0, i1.x, 1.0));
  vec3 m = max(0.5 - vec3(dot(x0, x0), dot(x12.xy, x12.xy),
      dot(x12.zw, x12.zw)), 0.0);
  m = m * m;
  m = m * m;
  vec3 x = 2.0 * fract(p * C.www) - 1.0;
  vec3 h = abs(x) - 0.5;
  vec3 ox = floor(x + 0.5);
  vec3 a0 = x - ox;
  m *= 1.79284291400159 - 0.85373472095314 * (a0 * a0 + h * h);
  vec3 g;
  g.x = a0.x * x0.x + h.x * x0.y;
  g.yz = a0.yz * x12.xz + h.yz * x12.yw;
  return 130.0 * dot(m, g);
}
`;var Je={maxColorCount:10},Ze=`#version 300 es
precision mediump float;

uniform float u_time;

uniform vec4 u_colorBack;
uniform vec4 u_colors[${Je.maxColorCount}];
uniform float u_colorsCount;
uniform float u_bandCount;
uniform float u_twist;
uniform float u_center;
uniform float u_proportion;
uniform float u_softness;
uniform float u_noise;
uniform float u_noiseFrequency;

in vec2 v_objectUV;

out vec4 fragColor;

${dr}
${xr}
${vr}

void main() {
  vec2 shape_uv = v_objectUV;

  float l = length(shape_uv);
  l = max(1e-4, l);

  float t = u_time;

  float angle = ceil(u_bandCount) * atan(shape_uv.y, shape_uv.x) + t;
  float angle_norm = angle / TWO_PI;

  float twist = 3. * max(u_twist, 0.);
  float twistPow = min(pow(l, -twist), 1e4);
  float offset = twistPow + angle_norm;
  float offsetAA = fwidth(twistPow) + min(fwidth(angle_norm), fwidth(fract(angle_norm + .5)));

  float shape = fract(offset);
  shape = 1. - abs(2. * shape - 1.);
  if (u_noise > 0.) {
    shape += u_noise * snoise(15. * pow(u_noiseFrequency, 2.) * shape_uv);
  }

  float midPow = pow(l, twist);
  float mid = smoothstep(.2, .2 + max(.8 * u_center, fwidth(midPow)), midPow);
  shape = mix(0., shape, mid);
  shape = max(shape, 0.);
  float shapeAA = max(2. * offsetAA * mid, fwidth(shape));

  float proportion = clamp(u_proportion, 0., 1.);
  float exponent = mix(.25, 1., proportion * 2.);
  exponent = mix(exponent, 10., max(0., proportion * 2. - 1.));
  float lift = clamp(-u_proportion, 0., 1.);
  float shapeScale = (1. - lift) * clamp(2. - u_proportion, 0., 1.);
  float aa = clamp(u_colorsCount * exponent * pow(max(shape, 1e-3), exponent - 1.) * shapeAA * shapeScale, 1e-4, 1.);
  shape = lift + shapeScale * pow(shape, exponent);

  float mixer = shape * u_colorsCount;
  vec4 gradient = u_colors[0];
  gradient.rgb *= gradient.a;

  float outerShape = 0.;
  for (int i = 1; i < ${Je.maxColorCount+1}; i++) {
    if (i > int(u_colorsCount)) break;

    float m = clamp(mixer - float(i - 1), 0., 1.);
    m = smoothstep(.5 - .5 * u_softness - aa, .5 + .5 * u_softness + aa, m);

    if (i == 1) {
      outerShape = m;
    }

    vec4 c = u_colors[i - 1];
    c.rgb *= c.a;
    gradient = mix(gradient, c, m);
  }

  float midAA = .1 * fwidth(twistPow);
  float outerMid = smoothstep(.2, .2 + midAA, midPow);
  outerShape = mix(0., outerShape, outerMid);

  vec3 color = gradient.rgb * outerShape;
  float opacity = gradient.a * outerShape;

  vec3 bgColor = u_colorBack.rgb * u_colorBack.a;
  color = color + bgColor * (1.0 - opacity);
  opacity = opacity + u_colorBack.a * (1.0 - opacity);

  ${gr}

  fragColor = vec4(color, opacity);
}
`;function Ce(e){if(Array.isArray(e))return e.length===4?e:e.length===3?[...e,1]:Q;if(typeof e!="string")return Q;let t,r,o,n=1;if(e.startsWith("#"))[t,r,o,n]=Mo(e);else if(e.startsWith("rgb")){let i=Uo(e);if(i===null)return Q;[t,r,o,n]=i}else if(e.startsWith("hsl")){let i=Fo(e);if(i===null)return Q;[t,r,o,n]=To(i)}else return console.error("Unsupported color format",e),Q;return[Re(t,0,1),Re(r,0,1),Re(o,0,1),Re(n,0,1)]}function Mo(e){if(e=e.replace(/^#/,""),(e.length===3||e.length===4)&&(e=e.split("").map(i=>i+i).join("")),e.length===6&&(e=e+"ff"),!/^[0-9a-f]{8}$/i.test(e))return console.warn("Invalid hex color"),Q;let t=parseInt(e.slice(0,2),16)/255,r=parseInt(e.slice(2,4),16)/255,o=parseInt(e.slice(4,6),16)/255,n=parseInt(e.slice(6,8),16)/255;return[t,r,o,n]}function Uo(e){let t=e.match(/^rgba?\s*\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*([0-9.]+))?\s*\)$/i);return t?[parseInt(t[1]??"0")/255,parseInt(t[2]??"0")/255,parseInt(t[3]??"0")/255,t[4]===void 0?1:parseFloat(t[4])]:null}function Fo(e){let t=e.match(/^hsla?\s*\(\s*(\d+)\s*,\s*(\d+)%\s*,\s*(\d+)%\s*(?:,\s*([0-9.]+))?\s*\)$/i);return t?[parseInt(t[1]??"0"),parseInt(t[2]??"0"),parseInt(t[3]??"0"),t[4]===void 0?1:parseFloat(t[4])]:null}function To(e){let[t,r,o,n]=e,i=t/360,s=r/100,a=o/100,c,u,f;if(r===0)c=u=f=a;else{let l=(h,y,v)=>(v<0&&(v+=1),v>1&&(v-=1),v<.16666666666666666?h+(y-h)*6*v:v<.5?y:v<.6666666666666666?h+(y-h)*(.6666666666666666-v)*6:h),p=a<.5?a*(1+s):a+s-a*s,_=2*a-p;c=l(_,p,i+1/3),u=l(_,p,i),f=l(_,p,i-1/3)}return[c,u,f,n]}var Re=(e,t,r)=>Math.min(Math.max(e,t),r),Q=[.5,.5,.5,1];var Ke="data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==";G();function br(e){let t=B(void 0),r=L(o=>{let n=e.map(i=>{if(i!=null){if(typeof i=="function"){let s=i,a=s(o);return typeof a=="function"?a:()=>{s(null)}}return i.current=o,()=>{i.current=null}}});return()=>{n.forEach(i=>i?.())}},e);return k(()=>e.every(o=>o==null)?null:o=>{t.current&&(t.current(),t.current=void 0),o!=null&&(t.current=r(o))},e)}function Qe(e){if(e.naturalWidth<1024&&e.naturalHeight<1024){if(e.naturalWidth<1||e.naturalHeight<1)return;let t=e.naturalWidth/e.naturalHeight;e.width=Math.round(t>1?1024*t:1024),e.height=Math.round(t>1?1024:1024/t)}}var Er=ct(tt(),1);async function Cr(e){let t={},r=[],o=i=>{try{return i.startsWith("/")||new URL(i),!0}catch{return!1}},n=i=>{try{return i.startsWith("/")?!1:new URL(i,window.location.origin).origin!==window.location.origin}catch{return!1}};return Object.entries(e).forEach(([i,s])=>{if(typeof s=="string"){let a=s||Ke;if(!o(a)){console.warn(`Uniform "${i}" has invalid URL "${a}". Skipping image loading.`);return}let c=new Promise((u,f)=>{let l=new Image;n(a)&&(l.crossOrigin="anonymous"),l.onload=()=>{Qe(l),t[i]=l,u()},l.onerror=()=>{console.error(`Could not set uniforms. Failed to load image at ${a}`),f()},l.src=a});r.push(c)}else if(s instanceof HTMLImageElement){let a=s.decode().then(()=>{Qe(s),t[i]=s});r.push(a)}else t[i]=s}),await Promise.all(r),t}var rt=we(function({fragmentShader:t,uniforms:r,webGlContextAttributes:o,speed:n=0,frame:i=0,width:s,height:a,minPixelRatio:c,maxPixelCount:u,mipmaps:f,style:l,...p},_){let[h,y]=T(!1),v=B(null),d=B(null),g=B(o);A(()=>((async()=>{let O=await Cr(r);v.current&&!d.current&&(d.current=new ue(v.current,t,O,g.current,n,i,c,u,f),y(!0))})(),()=>{d.current?.dispose(),d.current=null}),[t]),A(()=>{let C=!1;return(async()=>{let D=await Cr(r);C||d.current?.setUniforms(D)})(),()=>{C=!0}},[r,h]),A(()=>{d.current?.setSpeed(n)},[n,h]),A(()=>{d.current?.setMaxPixelCount(u)},[u,h]),A(()=>{d.current?.setMinPixelRatio(c)},[c,h]),A(()=>{d.current?.setFrame(i)},[i,h]);let P=br([v,_]);return(0,Er.jsx)("div",{ref:P,style:s!==void 0||a!==void 0?{width:typeof s=="string"&&isNaN(+s)===!1?+s:s,height:typeof a=="string"&&isNaN(+a)===!1?+a:a,...l}:l,...p})});rt.displayName="ShaderMount";function Pr(e,t){if(Object.keys(e).length!==Object.keys(t).length)return!1;for(let r in e){if(r==="colors"){let o=Array.isArray(e.colors),n=Array.isArray(t.colors);if(!o||!n){if(Object.is(e.colors,t.colors)===!1)return!1;continue}if(e.colors?.length!==t.colors?.length||!e.colors?.every((i,s)=>i===t.colors?.[s]))return!1;continue}if(Object.is(e[r],t[r])===!1)return!1}return!0}G();var Ar=ct(tt(),1),S={name:"Default",params:{...K,speed:.32,frame:0,colorBack:"#330000",colors:["#ffd1d1","#ff8a8a","#660000"],bandCount:4,twist:.1,center:.2,proportion:.5,softness:0,noiseFrequency:.4,noise:.2}},Un={name:"Opening",params:{...K,offsetX:-.4,offsetY:1,speed:.5,frame:0,colorBack:"#ff8b61",colors:["#fefff0","#ffd8bd","#ff8b61"],bandCount:2,twist:.3,center:.2,proportion:.5,softness:0,noiseFrequency:0,noise:0,scale:1}},Fn={name:"007",params:{...K,speed:1,frame:0,colorBack:"#E9E7DA",colors:["#000000"],bandCount:5,twist:.3,center:0,proportion:0,softness:0,noiseFrequency:.5,noise:0}},Tn={name:"Candy",params:{...K,speed:1,frame:0,colorBack:"#ffcd66",colors:["#6bbceb","#d7b3ff","#ff9fff"],bandCount:2,twist:.15,center:.2,proportion:.5,softness:1,noiseFrequency:.5,noise:0}};var ot=Se(function({speed:t=S.params.speed,frame:r=S.params.frame,colorBack:o=S.params.colorBack,colors:n=S.params.colors,bandCount:i=S.params.bandCount,twist:s=S.params.twist,center:a=S.params.center,proportion:c=S.params.proportion,softness:u=S.params.softness,noiseFrequency:f=S.params.noiseFrequency,noise:l=S.params.noise,fit:p=S.params.fit,rotation:_=S.params.rotation,scale:h=S.params.scale,originX:y=S.params.originX,originY:v=S.params.originY,offsetX:d=S.params.offsetX,offsetY:g=S.params.offsetY,worldWidth:P=S.params.worldWidth,worldHeight:C=S.params.worldHeight,...O}){let D={u_colorBack:Ce(o),u_colors:n.map(Ce),u_colorsCount:n.length,u_bandCount:i,u_twist:s,u_center:a,u_proportion:c,u_softness:u,u_noiseFrequency:f,u_noise:l,u_fit:Ye[p],u_scale:h,u_rotation:_,u_offsetX:d,u_offsetY:g,u_originX:y,u_originY:v,u_worldWidth:P,u_worldHeight:C};return(0,Ar.jsx)(rt,{...O,speed:t,frame:r,fragmentShader:Ze,uniforms:D})},Pr);G();z();be();z();var Ur=0,Fr=1;function Tr(e,t){Ur=e,Fr=t}var Br=()=>Ur,kr=()=>({width:1920,height:1080,fps:30,durationInFrames:Fr});var Mr=(e,t,r)=>3*(1-e)**2*e*t+3*(1-e)*e**2*r+e**3,Ee={linear:e=>e,quad:e=>e**2,poly:e=>t=>t**e,back:(e=1.70158)=>t=>t*t*((e+1)*t-e),circle:e=>1-Math.sqrt(1-e*e),cubic:e=>e**3,sin:e=>1-Math.cos(e*Math.PI/2),exp:e=>e===0?0:2**(10*(e-1)),in:e=>e,out:e=>t=>1-e(1-t),inOut:e=>t=>t<.5?e(t*2)/2:1-e(2-t*2)/2,bezier:(e,t,r,o)=>n=>{let i=0,s=1;if(n<=0||n>=1)return n;for(let a=0;a<18;a+=1){let c=(i+s)/2;Mr(c,e,r)<n?i=c:s=c}return Mr((i+s)/2,t,o)}};var Lo=X(null),Or=1920,Dr=1080,zr=(e,t)=>{Or=e,Dr=t},Ir=()=>J(Lo)??Br(),nt=()=>({...kr(),width:Or,height:Dr}),Hn={...Ee,ease:Ee.bezier(.42,0,1,1),bezierFn:Ee.bezier};var Nr=()=>0,Lr=e=>{};G();var it=30;function Vr(){let{fps:e}=nt();return Ir()*it/e}function Hr(){let e=nt();return k(()=>({...e,fps:it,durationInFrames:e.durationInFrames*it/e.fps}),[e])}ee();var Vo=["#52527a","#3a3a5c","#232338"];function Wr({speed:e=1,colors:t=Vo,colorBack:r="#12121a",bandCount:o=4,twist:n=.1,softness:i=.2,className:s,...a}){let c=Vr(),{fps:u,width:f,height:l}=Hr(),[p]=T(()=>Nr("shader-swirl")),_=L(h=>{h&&requestAnimationFrame(()=>requestAnimationFrame(()=>Lr(p)))},[p]);return j("div",{ref:_,className:s,style:{position:"absolute",inset:0},children:j(ot,{speed:0,frame:c/u*e*1e3,colors:t,colorBack:r,bandCount:o,twist:n,softness:i,fit:"cover",width:f,height:l,...a})})}ee();var Gr={speed:1,colorBack:"#ff7a3d",colors:["#fff4d6","#ffc98b","#ff7a3d"],bandCount:2,twist:.3,center:.2,softness:.2,noise:0,offsetY:.9};function jr({speed:e=1,...t}){return j(Wr,{...Gr,...t,speed:Gr.speed*e})}z();var Ho;function qr(e){Ho=typeof e=="string"?e:void 0}function st(e,t){if(Array.isArray(t)){if(!Array.isArray(e)||e.length!==t.length)throw Error("\u8BF7\u4FDD\u7559\u793A\u4F8B\u7684\u9879\u76EE\u6570\u91CF");return t.map((r,o)=>st(e[o],r))}if(t&&typeof t=="object"){if(!e||typeof e!="object"||Array.isArray(e))throw Error("\u8BF7\u8F93\u5165 JSON \u5BF9\u8C61");let r=e,o=t;if(Object.keys(r).some(n=>!Object.hasOwn(o,n)))throw Error("\u5B58\u5728\u672A\u77E5\u53C2\u6570");return Object.fromEntries(Object.entries(o).map(([n,i])=>[n,Object.hasOwn(r,n)?st(r[n],i):i]))}if(typeof e!=typeof t)throw Error("\u53C2\u6570\u7C7B\u578B\u4E0E\u793A\u4F8B\u4E0D\u540C");if(typeof e=="number"&&(!Number.isFinite(e)||Math.abs(e)>1e9))throw Error("\u6570\u503C\u8D85\u51FA\u652F\u6301\u8303\u56F4");if(typeof e=="string"&&(e.length>240||/\b(?:url\s*\(|https?:|data:|file:)/i.test(e)))throw Error("\u8BF7\u8F93\u5165\u4E0D\u542B\u5916\u90E8\u7D20\u6750\u94FE\u63A5\u7684\u77ED\u6587\u5B57");if(typeof t=="string"&&/^#[a-f0-9]{6}$/i.test(t)&&(typeof e!="string"||!/^#[a-f0-9]{6}$/i.test(e)))throw Error("\u989C\u8272\u8BF7\u7528\u516D\u4F4D\u5341\u516D\u8FDB\u5236");return e}function $r(e){let t=document.querySelector("#remocn-host"),r=document.querySelector("#root"),o=t.parentElement.getBoundingClientRect(),n=t.dataset.shader==="true",i=n?Math.round(o.width):Number(t.dataset.width),s=n?Math.round(o.height):Number(t.dataset.height),a=Number(t.dataset.frames),c=Number(r.dataset.duration),u=window.__OC_VARS??{};t.style.width=i+"px",t.style.height=s+"px",t.style.transform="translate(-50%,-50%) scale("+Math.min(o.width/i,o.height/s)+")";let f=window.gsap.timeline({paused:!0});window.__timelines={root:f},u.bg==="transparent"&&r.classList.add("bg-transparent");try{let l=JSON.parse(document.querySelector("#remocn-default").textContent),p=st(typeof u.props=="string"?JSON.parse(u.props):u.props??{},l);if(n){if(!document.createElement("canvas").getContext("webgl2"))throw Error("\u6B64\u7248\u5F0F\u9700\u8981 WebGL 2");window.ODSeek=()=>new Promise(y=>requestAnimationFrame(()=>requestAnimationFrame(()=>y())))}qr(p.shotCaption),zr(i,s);let _={value:0},h=()=>{Tr(Math.min(a-1,Math.round(_.value)),a),N(w(e,p),t)};h(),f.to(_,{value:a-1,duration:c,ease:"none",onUpdate:h})}catch(l){t.dataset.error=l.message,t.textContent="\u52A8\u6548\u6570\u636E\u6709\u8BEF\u3002"+t.dataset.error,f.set({},{},c)}}$r(jr);})();
